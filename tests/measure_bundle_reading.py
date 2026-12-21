"""Compare UTF-8 bytes read on fixed Bundle paths. See bundle-reading.md."""
from pathlib import Path
import argparse
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
SKILL = Path("skills/execute-implementation-bundle")
BASE = "75741b1e56be7c7dd0fa4255409e237dafa3bbd3"

# Count each section once, even if two steps require it.
START = ("依頼の範囲と担当", "ローカルで既定ブランチを使う場合", "commit 前の検査", "禁止事項")
CLOSE = START + ("引き渡し前の検証", "メールアドレスの保護", "Bundle の commit メッセージ")
PUSH = START + ("メールアドレスの保護", "push 前の検査", "両経路の取り込み後")


def measure(revision=None):
    def read(name):
        path = SKILL / name
        if revision:
            data = subprocess.check_output(["git", "show", f"{revision}:{path.as_posix()}"], cwd=ROOT)
        else:
            data = (ROOT / path).read_bytes()
        return data.decode("utf-8").replace("\r\n", "\n")

    body = read("SKILL.md")
    workflow = read("references/git-workflow.md")
    parts = re.split(r"(?m)(?=^## )", workflow)[1:]
    sections = {part.splitlines()[0][3:]: part for part in parts}
    if len(parts) != len(sections):
        raise ValueError("Duplicate Git workflow heading")
    resume = ("acceptance-resume.md",)
    review = ("agent-codex.md", "delegation.md")
    if "references/assignments.md" in body:
        review += ("assignments.md",)

    def size(headings=(), files=()):
        git = "".join(sections[h] for h in dict.fromkeys(headings))
        refs = "".join(read("references/" + f) for f in dict.fromkeys(files))
        return len((body + git + refs).encode("utf-8"))

    return {
        "audit": size(),
        "start": size(START),
        "resume": size(START, resume),
        "risk": size(CLOSE, review),
        "push": size(PUSH, resume),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", action="store_true", help="read the pre-change commit from Git")
    args = parser.parse_args()
    for route, total in measure(BASE if args.baseline else None).items():
        print(route, total)
