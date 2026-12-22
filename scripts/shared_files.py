"""Check shared skill copies, or regenerate them from their canonical files with --apply."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
import stat
import tempfile

from bocchi_config import REPO_ROOT

# Each output retains the original filename. Python originals also ship in their own skill.
EXECUTE = "execute-implementation-bundle"
PUBLISH = "repo-changelog-publish"
SIGN = "git-privacy-signing"
SHARED = (
    ("rules/issue-format.md", ("document-issue-manager",)),
    ("rules/git-workflow.md", (EXECUTE, PUBLISH, SIGN)),
    ("rules/git-privacy-signing.md", (SIGN,)),
    ("rules/out-of-loop.md", (PUBLISH,)),
    (f"skills/{EXECUTE}/scripts/check_git_scope.py", (PUBLISH,)),
    (f"skills/{EXECUTE}/scripts/bocchi_markdown.py", ("implementation-governance-init",)),
)


def mapping() -> dict[Path, Path]:
    """Only allow direct references/scripts children, never arbitrary output paths."""
    outputs = {}
    for source, skills in SHARED:
        if re.fullmatch(r"rules/[a-z0-9-]+\.md", source):
            folder = "references"
        elif re.fullmatch(rf"skills/{EXECUTE}/scripts/[a-z0-9_]+\.py", source):
            folder = "scripts"
        else:
            raise ValueError(f"invalid shared source: {source}")
        for skill in skills:
            if not re.fullmatch(r"[a-z0-9-]+", skill):
                raise ValueError(f"invalid skill name: {skill}")
            target = Path("skills", skill, folder, Path(source).name)
            if target in outputs or target == Path(source):
                raise ValueError(f"duplicate or self-referencing output: {target}")
            outputs[target] = Path(source)
    return outputs


def check_path(root: Path, relative: Path, *, optional: bool = False) -> None:
    """Reject links (including junctions) at every level, even when dangling."""
    path = root
    for part in relative.parts:
        path /= part
        try:
            info = path.lstat()
        except FileNotFoundError:
            if optional and path == root / relative:
                return
            raise
        if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
            raise ValueError(f"linked path: {path}")
    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
        raise ValueError(f"expected an unlinked regular file: {relative}")


def shared_bytes(root: Path, names: list[str] | None = None) -> dict[Path, bytes]:
    """Validate the entire selected set before any writes and read each source once."""
    sources = {}
    copies = {}
    for target, source in mapping().items():
        skill = target.parts[1]
        include = names is None or skill in names
        original = names is not None and source.parts[0] == "skills" and source.parts[1] in names
        if not include and not original:
            continue
        if source not in sources:
            check_path(root, source)
            sources[source] = (root / source).read_bytes()
        if original:
            copies[source] = sources[source]
        if include:
            check_path(root, Path("skills", skill, "SKILL.md"))
            check_path(root, target, optional=True)
            copies[target] = sources[source]
    return copies


def regenerate(root: Path, apply: bool) -> list[str]:
    copies = shared_bytes(root)
    changes = [rel for rel, data in copies.items()
               if not (root / rel).exists() or (root / rel).read_bytes() != data]
    if apply:
        for rel in changes:
            check_path(root, rel, optional=True)
            dest = root / rel
            stream = tempfile.NamedTemporaryFile(dir=dest.parent, delete=False)
            tmp = Path(stream.name)
            try:
                with stream:
                    stream.write(copies[rel])
                tmp.chmod(stat.S_IMODE(dest.stat().st_mode) if dest.exists() else 0o644)
                os.replace(tmp, dest)
            finally:
                tmp.unlink(missing_ok=True)
    return [rel.as_posix() for rel in changes]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true", help="regenerate differing copies")
    args = parser.parse_args()
    try:
        changes = regenerate(REPO_ROOT, args.apply)
    except (OSError, ValueError) as error:
        print(json.dumps({"error": str(error)}))
        return 2
    print(json.dumps({"mode": "apply" if args.apply else "check", "changed": changes}, indent=2))
    return int(bool(changes) and not args.apply)


if __name__ == "__main__":
    raise SystemExit(main())
