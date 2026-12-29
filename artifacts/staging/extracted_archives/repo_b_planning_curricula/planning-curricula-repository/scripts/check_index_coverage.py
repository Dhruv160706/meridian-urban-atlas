"""Confirm that every repository file is linked from the master index."""
import re
import sys
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / "00_MASTER_INDEX.md"


def main():
    text = INDEX.read_text(encoding="utf-8")
    linked = set()
    for target in re.findall(r"\[[^\]]*\]\(([^)]+)\)", text):
        if target.startswith(("http://", "https://", "mailto:")):
            continue
        target = unquote(target.split("#", 1)[0]).replace("\\", "/")
        if target:
            linked.add(target)
    actual = {
        p.relative_to(ROOT).as_posix()
        for p in ROOT.rglob("*")
        if p.is_file() and ".git" not in p.parts
    }
    missing = sorted(actual - linked)
    dead_targets = sorted(link for link in linked if link not in actual)
    if missing or dead_targets:
        print(f"Index coverage failed: {len(missing)} unlinked files, {len(dead_targets)} invalid local links")
        for item in missing:
            print("UNLINKED " + item)
        for item in dead_targets:
            print("INVALID  " + item)
        return 1
    print(f"Index coverage passed: all {len(actual)} files, including the index itself, are linked; no invalid local targets.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
