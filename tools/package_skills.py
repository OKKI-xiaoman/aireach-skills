"""Build standalone directories and ZIPs from the shared AiReach Python client."""
from argparse import ArgumentParser
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
TRADE = "okki-aireach-import-export-query"
RUNTIME = ("cli.py", "aireach_auth.py")
PACKAGES = {
    "okki-aireach-discovered-prospects-query": (),
    "okki-aireach-email-validity-check": (),
    TRADE: ("references/trade-query.md",),
    "okki-aireach-maintain-ideal-buyer-profile": (),
}


def build(runtime):
    shared = {"scripts/" + name: (runtime / name).read_bytes() for name in RUNTIME}
    target = ROOT / "downloads"
    target.mkdir(exist_ok=True)
    for slug, references in PACKAGES.items():
        skill = SKILLS / slug
        files = {path: (skill / path).read_bytes() for path in ("SKILL.md", *references)}
        if files["SKILL.md"].splitlines()[:2] != [b"---", ("name: " + slug).encode()]:
            raise ValueError("Check the Skill name in " + slug)
        (skill / "scripts").mkdir(exist_ok=True)
        for path, data in shared.items():
            if (skill / path).resolve() != (runtime / Path(path).name).resolve():
                (skill / path).write_bytes(data)
        with ZipFile(target / (slug + ".zip"), "w") as archive:
            for path, data in {**files, **shared}.items():
                entry = ZipInfo(slug + "/" + path)
                entry.create_system = 3
                entry.external_attr = 0o100644 << 16
                archive.writestr(entry, data, compress_type=ZIP_DEFLATED)
        print(slug)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--runtime", type=Path, default=SKILLS / TRADE / "scripts",
                        help="Directory containing the portable AiReach Python client")
    build(parser.parse_args().runtime)
