"""Read-only local preflight. The caller separately confirms approval and queries the live ref."""
import json
import os
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from verify_history import git, require, verify


def check(plan):
    repo = Path(plan["repo"]).resolve()
    approval = plan["approval"]
    require(approval["action"] == "replace-email-signing-history")
    require(type(approval["signed"]) is bool)
    require(plan["ref"] == approval["ref"] and plan["ref"].startswith("refs/heads/"))
    git(repo, "check-ref-format", plan["ref"])
    urls = git(repo, "remote", "get-url", "--push", "--all", "origin").decode().splitlines()
    require(urls == [approval["url"]] and approval["url"] and not approval["url"].startswith("-"))
    old = approval["old"].encode("ascii")
    new = approval["new"].encode("ascii")
    live = plan["live"].encode("ascii")
    require(old != new and live in (old, new))
    require(git(repo, "rev-parse", "--verify", "HEAD").strip() == new)
    require(not git(repo, "status", "--porcelain", "--untracked-files=all"))
    source = os.environ.pop("BOCCHI_OLD_EMAIL", "").encode()
    target = os.environ.pop("BOCCHI_EXPECTED_EMAIL", "").encode()
    key = os.environ.pop("BOCCHI_SIGNER", "").upper().encode()
    require(not approval["signed"] or key)
    result = verify(repo, old, new, source, target, key if approval["signed"] else None)
    require(result["changed_fields"] or result["verified_signatures"])
    return "already_current" if live == new else "matched"


if __name__ == "__main__":
    try:
        outcome = check(json.load(sys.stdin))
    except (OSError, KeyError, ValueError, TypeError, AttributeError, IndexError,
            subprocess.CalledProcessError):
        outcome = "blocked"
    print(json.dumps({"result": outcome}))
    raise SystemExit(2 if outcome == "blocked" else 0)
