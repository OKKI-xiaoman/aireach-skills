"""AiReach OAuth settings, isolated by gateway environment."""
import base64
import hashlib
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import os
from pathlib import Path
import re
import secrets
import ssl
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request


CLIENT = "accio-work"
ENVIRONMENTS = ("prod",)
PORTALS = {"prod": "https://oauth.xiaoman.cn"}


def settings(env):
    return Path.home() / ".okki-agent" / "aireach" / (env + ".json")


def token(env):
    try:
        data = json.loads(settings(env).read_text("utf-8"))
    except (FileNotFoundError, ValueError):
        return ""
    if isinstance(data, dict) and data.get("client_id") == CLIENT and data.get("gateway_env") == env:
        value = data.get("pat_token")
        if isinstance(value, str) and value.startswith("pat_"):
            return value
    return ""


def status(env):
    return {"logged_in": bool(token(env)), "client_id": CLIENT, "gateway_env": env,
            "settings_path": str(settings(env))}


def save_token(env, value):
    target = settings(env)
    target.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", dir=target.parent, delete=False) as tmp:
        json.dump({"client_id": CLIENT, "gateway_env": env, "pat_token": value}, tmp)
    try:
        os.replace(tmp.name, target)
    finally:
        Path(tmp.name).unlink(missing_ok=True)


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def post(url, body, headers=None, env=None):
    ctx = ssl.create_default_context()
    request = urllib.request.Request(url, data=json.dumps(body).encode(),
                                     headers={"Content-Type": "application/json", **(headers or {})})
    opener = urllib.request.build_opener(NoRedirect(), urllib.request.HTTPSHandler(context=ctx))
    try:
        with opener.open(request, timeout=60) as resp:
            data = json.load(resp)
    except urllib.error.HTTPError as exc:
        hint = ""
        if exc.code == 401 and env:
            hint = f" Run python3 scripts/cli.py auth login --gateway-env {env}."
        elif exc.code == 403:
            hint = " Check AiReach account permissions."
        raise RuntimeError(f"Gateway HTTP {exc.code}.{hint}") from None
    if not isinstance(data, dict):
        raise ValueError("Unexpected gateway response")
    return data


def exchange(env, code, verifier):
    reply = post(PORTALS[env] + "/v1/pats/exchange", {
        "delivery_code": code, "client_id": CLIENT, "code_verifier": verifier,
    })
    for obj in (reply, reply.get("data"), reply.get("result")):
        if isinstance(obj, dict):
            for key in ("pat_token", "pat", "token", "patToken", "access_token", "bearer_token"):
                value = obj.get(key)
                if isinstance(value, str) and value.startswith("pat_"):
                    save_token(env, value)
                    return
    raise ValueError("No PAT in portal response")


AUTHORIZED_HTML = '''<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>OKKI AiReach 已授权成功</title>
  <style>
    :root { color-scheme: light dark; }
    * { box-sizing: border-box; }
    body { margin: 0; min-height: 100vh; font-family: "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", Arial, sans-serif; background: linear-gradient(105deg, #f5fbff 0%, #c4e5ff 45%, #c9f3f0 100%); color: #141414; }
    .page { min-height: 100vh; display: grid; place-items: center; padding: 40px 20px; }
    .shell { width: min(640px, 100%); }
    .logo { color: #0a6aff; font-size: 32px; font-weight: 800; letter-spacing: 1px; line-height: 28px; text-align: center; margin-bottom: 32px; }
    .card { background: #fff; border-radius: 20px; padding: 52px 60px; box-shadow: 0 2px 20px 1px rgba(0, 0, 0, .04); text-align: center; }
    .mark { width: 72px; height: 72px; margin: 0 auto 28px; border-radius: 50%; display: grid; place-items: center; background: #141414; color: #fff; font-size: 38px; line-height: 1; }
    h1 { margin: 0 0 14px; font-size: 34px; font-weight: 600; line-height: 46px; }
    p { margin: 0; color: #5d6b82; font-size: 17px; line-height: 1.9; }
    @media (prefers-color-scheme: dark) { body { background: linear-gradient(105deg, #0b1220 0%, #10263d 45%, #0f2b2a 100%); color: #f8fafc; } .card { background: #111827; box-shadow: 0 2px 20px 1px rgba(0, 0, 0, .35); } .mark { background: #fff; color: #111827; } .logo { color: #6ea8ff; } p { color: #cbd5e1; } }
    @media (max-width: 560px) {
      .card { padding: 38px 22px; }
      .mark { width: 60px; height: 60px; margin-bottom: 22px; }
      h1 { font-size: 24px; line-height: 1.4; }
      p { font-size: 15px; }
    }
  </style>
</head>
<body>
  <div class="page">
    <div class="shell">
      <div class="logo">OKKI</div>
      <main class="card">
        <div class="mark" aria-hidden="true">✓</div>
        <h1>OKKI AiReach 已授权成功</h1>
        <p>你现在可以关闭此页面，回到客户端继续使用 OKKI AiReach。</p>
      </main>
    </div>
  </div>
</body>
</html>
'''


class Callback(BaseHTTPRequestHandler):
    timeout = 5

    def log_message(self, *args):
        pass  # The callback URL contains a single-use code.

    def reply(self, status_code, message, content_type="text/plain"):
        self.send_response(status_code)
        self.send_header("Content-Type", content_type + "; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Referrer-Policy", "no-referrer")
        self.end_headers()
        self.wfile.write(message.encode())

    def do_GET(self):
        url = urllib.parse.urlsplit(self.path)
        query = dict(urllib.parse.parse_qsl(url.query))
        if url.path != "/callback" or query.get("state") != self.server.state:
            return self.reply(400, "请使用本次授权链接。")
        code = query.get("delivery_code") or query.get("code") or query.get("deliveryCode")
        if not code:
            return self.reply(400, "未完成授权，请返回授权页重试。")
        self.server.done = True
        try:
            exchange(self.server.env, code, self.server.verifier)
        except (OSError, RuntimeError, ValueError):
            return self.reply(502, "授权未保存，请返回客户端重新授权。")
        self.reply(200, AUTHORIZED_HTML, "text/html")


def listener(env, port=3000):
    server = HTTPServer(("127.0.0.1", port), Callback)
    server.env = env
    server.done = False
    server.state = secrets.token_hex(24)
    server.verifier = secrets.token_urlsafe(32)
    digest = hashlib.sha256(server.verifier.encode()).digest()
    server.callback = f"http://127.0.0.1:{server.server_port}/callback"
    server.url = PORTALS[env] + "/pats?" + urllib.parse.urlencode({
        "client_id": CLIENT, "callback_uri": server.callback, "response_type": "token",
        "state": server.state, "code_challenge_method": "S256",
        "code_challenge": base64.urlsafe_b64encode(digest).decode().rstrip("="),
    })
    return server


def serve(server, seconds):
    deadline = time.monotonic() + seconds
    while not server.done:
        server.timeout = deadline - time.monotonic()
        if server.timeout <= 0:
            break
        server.handle_request()


def login(env, timeout):
    match = re.fullmatch(r"([1-9][0-9]*)([sm]?)", timeout)
    if not match:
        raise ValueError("Expected --timeout 30m or 90s")
    seconds = int(match[1]) * (60 if match[2] == "m" else 1)
    if seconds > 3600:
        raise ValueError("Maximum timeout is 60m")
    settings(env).parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    cmd = [sys.executable, str(Path(__file__).resolve()), env, str(seconds)]
    opts = {"stdin": subprocess.DEVNULL, "stdout": subprocess.PIPE, "stderr": subprocess.DEVNULL}
    if sys.platform == "win32":
        opts["creationflags"] = subprocess.CREATE_NEW_PROCESS_GROUP | 0x00000008  # DETACHED_PROCESS
    else:
        opts["start_new_session"] = True
    worker = subprocess.Popen(cmd, **opts)
    with worker.stdout as pipe:
        line = pipe.readline()
    if not line:
        worker.wait(timeout=3)
        raise RuntimeError("Unable to start the callback. Check 127.0.0.1:3000 and retry login.")
    return json.loads(line)


if __name__ == "__main__":
    gateway, duration = sys.argv[1:]
    with listener(gateway) as callback:
        print(json.dumps({"authorization_url": callback.url, "callback_url": callback.callback,
                          "gateway_env": gateway, "client_id": CLIENT, "helper_pid": os.getpid(),
                          "timeout_seconds": int(duration)}), flush=True)
        serve(callback, int(duration))
