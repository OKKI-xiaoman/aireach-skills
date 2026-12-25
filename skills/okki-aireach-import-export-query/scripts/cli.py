"""OKKI AiReach Skill entry point. Only the gateway defines AiReach business tools."""
import argparse
import json
from pathlib import Path
import sys

import aireach_auth as auth


VERSION = "0.0.13"


GATEWAYS = {
    "prod": "https://oauth-gateway.xiaoman.cn/mcp/aireach/jsonrpc/accio_work_aireach",
}


def rpc(env, method, params):
    token = auth.token(env)
    if not token:
        raise RuntimeError(f"Run python3 scripts/cli.py auth login --gateway-env {env}")
    headers = {"Authorization": "Bearer " + token, "X-Okki-Caller-Client": "skills",
               "X-Okki-Caller-Plugin": "aireach", "X-Okki-Caller-Plugin-Version": VERSION}
    reply = auth.post(GATEWAYS[env], {"jsonrpc": "2.0", "id": 1, "method": method, "params": params}, headers, env)
    if reply.get("error"):
        error = reply["error"]
        message = error.get("message") if isinstance(error, dict) else error
        raise RuntimeError(str(message).replace(token, "[redacted]"))
    result = reply.get("result")
    if not isinstance(result, dict):
        raise RuntimeError("Invalid MCP response")
    if result.get("isError"):
        raise RuntimeError(str(content(result)).replace(token, "[redacted]"))
    if method == "tools/list" and (not isinstance(result.get("tools"), list) or not result["tools"]):
        raise RuntimeError("No MCP tools available. Check AiReach permissions.")
    if method == "tools/call":
        body = content(result)
        if isinstance(body, dict) and body.get("code") == -1:
            details = body.get("data")
            code = details.get("error_code") if isinstance(details, dict) else None
            message = body.get("msg") or "AiReach request failed"
            raise RuntimeError(f"{code or 'AIREACH_ERROR'}: {message}".replace(token, "[redacted]"))
    return result


def content(result):
    if "structuredContent" in result:
        return result["structuredContent"]
    texts = [part["text"] for part in result.get("content", []) if isinstance(part, dict) and part.get("text")]
    if len(texts) == 1:
        try:
            return json.loads(texts[0])
        except ValueError:
            return texts[0]
    return texts or result


def tool(options):
    env = options.gateway_env
    if not options.name or options.help:
        listing = rpc(env, "tools/list", {})
        if not options.name:
            return {"data": listing}
        for entry in listing.get("tools", []):
            if entry["name"] == options.name:
                return {"data": entry}
        raise ValueError(f"Unknown tool: {options.name}")
    raw = options.input
    if options.input_file:
        raw = options.input_file.read_text("utf-8")
    elif raw is None and not sys.stdin.isatty():
        raw = sys.stdin.read()
    if not raw:
        raise ValueError("Supply a JSON object with --input, --input-file or stdin")
    arguments = json.loads(raw)
    if not isinstance(arguments, dict):
        raise ValueError("Expected a JSON object")
    meta = {"tool_name": options.name, "gateway_env": env, "jsonrpc_url": GATEWAYS[env]}
    if options.dry_run:
        return {"dry_run": True, "data": {"arguments": arguments}, "meta": meta}
    result = rpc(env, "tools/call", {"name": options.name, "arguments": arguments})
    return {"data": content(result), "meta": meta}


def main(argv=None):
    parser = argparse.ArgumentParser(prog="python3 scripts/cli.py", description="OKKI AiReach")
    parser.add_argument("--version", action="version", version=VERSION)
    commands = parser.add_subparsers(dest="command", required=True)
    remote = commands.add_parser("tool", help="Discover and call MCP tools", add_help=False)
    remote.add_argument("name", nargs="?")
    remote.add_argument("-h", "--help", action="store_true")
    remote.add_argument("--gateway-env", choices=auth.ENVIRONMENTS, default="prod")
    remote.add_argument("--dry-run", action="store_true")
    inputs = remote.add_mutually_exclusive_group()
    inputs.add_argument("--input")
    inputs.add_argument("--input-file", type=Path)
    account = commands.add_parser("auth", help="Manage AiReach authorization")
    actions = account.add_subparsers(dest="action", required=True)
    for name in ("status", "login", "logout"):
        action = actions.add_parser(name)
        action.add_argument("--gateway-env", choices=auth.ENVIRONMENTS, default="prod")
        if name == "login":
            action.add_argument("--client-id", choices=[auth.CLIENT], default=auth.CLIENT)
            action.add_argument("--timeout", default="30m")
            action.add_argument("--detach", action="store_true", help="Login always returns the URL immediately")

    options = parser.parse_args(argv)
    if options.command == "tool":
        payload = tool(options)
    elif options.action == "login":
        payload = {"data": auth.login(options.gateway_env, options.timeout)}
    else:
        if options.action == "logout":
            auth.settings(options.gateway_env).unlink(missing_ok=True)
        payload = {"data": auth.status(options.gateway_env)}
    print(json.dumps({"success": True, **payload}, ensure_ascii=False))


if __name__ == "__main__":
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    try:
        main()
    except (ValueError, RuntimeError, OSError) as error:
        print(json.dumps({"success": False, "error": str(error)}, ensure_ascii=False), file=sys.stderr)
        sys.exit(1)
