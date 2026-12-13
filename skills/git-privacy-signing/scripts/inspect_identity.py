"""Check effective local identity against a privately supplied, confirmed address."""
import argparse
import json
import os
import re
import subprocess
from pathlib import Path


def inspect(repo, expected, personal=False):
    if any(os.getenv(k) for k in ("GIT_DIR", "GIT_WORK_TREE", "GIT_COMMON_DIR", "GIT_INDEX_FILE")):
        return False
    root = subprocess.run(["git", "-C", repo, "rev-parse", "--show-toplevel"],
                          check=True, capture_output=True).stdout
    if Path(os.fsdecode(root.rstrip(b"\r\n"))).resolve() != Path(repo).resolve():
        return False
    if not expected or not re.fullmatch(r"[^@\s<>]+@[^@\s<>]+", expected):
        return False
    if not personal and not expected.endswith("@users.noreply.github.com"):
        return False
    for field in ("GIT_AUTHOR_IDENT", "GIT_COMMITTER_IDENT"):
        ident = subprocess.run(["git", "-C", repo, "var", field], check=True,
                               capture_output=True).stdout
        match = re.fullmatch(rb"[^<>\r\n]+ <([^<>]+)> \d+ [+-]\d{4}\r?\n?", ident)
        if not match or match[1] != expected.encode():
            return False
    return True


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", required=True)
    parser.add_argument("--allow-personal", action="store_true")
    args = parser.parse_args()
    try:
        ok = inspect(args.repo, os.environ.pop("BOCCHI_EXPECTED_EMAIL", ""), args.allow_personal)
    except (OSError, subprocess.CalledProcessError):
        ok = False
    print(json.dumps({"identity_matches": ok}))
    raise SystemExit(0 if ok else 2)
