#!/usr/bin/env python3
"""Install or update this repository's skills into an agent's skill directory.

Dry-run by default: prints a JSON plan and writes nothing. `--apply` writes only
to the destination skill directory and the backup directory, never inside this
repository. An existing same-name skill that this tool did not install is
"unmanaged" and is left alone unless `--adopt` is given; anything overwritten is
backed up first.
"""

from __future__ import annotations

import argparse
import datetime as dt
import difflib
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bocchi_config import REPO_ROOT, expand, is_inside, load_config, read_version  # noqa: E402

MARKER = ".bocchi-for-loop.json"
SOURCE_ID = "bocchi-for-loop"
IGNORED_PARTS = {"__pycache__"}
IGNORED_SUFFIXES = {".pyc", ".pyo"}
DEFAULT_DIRS = {"codex": "~/.codex/skills", "claude": "~/.claude/skills"}
DEFAULT_BACKUP = "~/.config/bocchi-for-loop/backups"


def skill_files(root: Path) -> dict[str, bytes]:
    files: dict[str, bytes] = {}
    if not root.is_dir():
        return files
    for path in sorted(root.rglob("*")):
        rel = path.relative_to(root)
        if not path.is_file() or rel.as_posix() == MARKER:
            continue
        if IGNORED_PARTS.intersection(rel.parts) or path.suffix in IGNORED_SUFFIXES:
            continue
        files[rel.as_posix()] = path.read_bytes()
    return files


def read_marker(skill_dir: Path) -> dict | None:
    marker = skill_dir / MARKER
    if not marker.is_file():
        return None
    try:
        return json.loads(marker.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {"source": "<unreadable>"}


def text_diff(name: str, rel: str, old: bytes | None, new: bytes | None) -> list[str]:
    def lines(data: bytes | None) -> list[str]:
        if data is None:
            return []
        try:
            return data.decode("utf-8").splitlines(keepends=True)
        except UnicodeDecodeError:
            return ["<binary>\n"]

    return list(
        difflib.unified_diff(
            lines(old), lines(new), f"installed/{name}/{rel}", f"repository/{name}/{rel}"
        )
    )


def plan_skill(name: str, source: Path, dest_root: Path, version: str, adopt: bool, with_diff: bool) -> dict:
    dest = dest_root / name
    new = skill_files(source)
    entry: dict[str, object] = {"name": name, "dest": str(dest)}
    if dest.exists() and not dest.is_dir():
        entry["state"] = "conflict"
        entry["reason"] = "destination exists and is not a directory"
        return entry
    old = skill_files(dest)
    added = sorted(set(new) - set(old))
    removed = sorted(set(old) - set(new))
    changed = sorted(rel for rel in set(new) & set(old) if new[rel] != old[rel])
    entry.update(added=added, changed=changed, removed=removed)
    content_same = not (added or removed or changed)

    marker = read_marker(dest) if dest.is_dir() else None
    if not dest.exists():
        entry["state"] = "new"
    elif marker is None:
        entry["state"] = "unmanaged-adopt" if adopt else "unmanaged"
        if not adopt:
            entry["reason"] = "same-name skill was not installed by this tool; rerun with --adopt to take it over (it is backed up first)"
    elif marker.get("source") != SOURCE_ID:
        entry["state"] = "conflict"
        entry["reason"] = f"owned by another source: {marker.get('source')!r}"
    elif content_same and marker.get("version") == version:
        entry["state"] = "unchanged"
    else:
        entry["state"] = "update"
    entry["content_identical"] = content_same
    if with_diff and not content_same:
        diff: list[str] = []
        for rel in added + changed + removed:
            diff.extend(text_diff(name, rel, old.get(rel), new.get(rel)))
        entry["diff"] = "".join(diff)
    return entry


def install(name: str, source: Path, dest_root: Path, version: str, backup_root: Path | None) -> str | None:
    dest = dest_root / name
    backup_path = None
    if dest.exists() and backup_root is not None:
        backup_path = backup_root / name
        shutil.copytree(dest, backup_path, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    dest_root.mkdir(parents=True, exist_ok=True)
    staging = dest_root / f".{name}.bocchi-staging"
    if staging.exists():
        shutil.rmtree(staging)
    shutil.copytree(source, staging, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "*.pyo"))
    (staging / MARKER).write_text(
        json.dumps({"source": SOURCE_ID, "version": version}, indent=2) + "\n", encoding="utf-8"
    )
    if dest.exists():
        shutil.rmtree(dest)
    staging.rename(dest)
    return str(backup_path) if backup_path else None


def resolve_targets(args: argparse.Namespace, config: dict) -> list[tuple[str, Path]]:
    sync = config.get("sync", {})
    if args.dest:
        return [("custom", args.dest.expanduser())]
    names = ["codex", "claude"] if args.target == "all" else [args.target] if args.target else sync.get("targets", ["codex"])
    targets = []
    for name in names:
        if name not in DEFAULT_DIRS:
            raise SystemExit(f"unknown target: {name}")
        targets.append((name, expand(sync.get(f"{name}_skills_dir", DEFAULT_DIRS[name]))))
    return targets


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--target", choices=["codex", "claude", "all"], help="default: sync.targets in the user config, else codex")
    parser.add_argument("--dest", type=Path, help="explicit destination skill directory (overrides --target)")
    parser.add_argument("--skill", action="append", help="limit to this skill (repeatable)")
    parser.add_argument("--apply", action="store_true", help="write changes; default is a dry run")
    parser.add_argument("--adopt", action="store_true", help="take over same-name skills not installed by this tool")
    parser.add_argument("--diff", action="store_true", help="include unified diffs in the report")
    parser.add_argument("--backup-dir", type=Path, help="default: sync.backup_dir in the user config")
    args = parser.parse_args(argv)

    config = load_config()
    version = read_version()
    skills_root = REPO_ROOT / "skills"
    names = sorted(p.name for p in skills_root.iterdir() if (p / "SKILL.md").is_file())
    if args.skill:
        unknown = sorted(set(args.skill) - set(names))
        if unknown:
            raise SystemExit(f"unknown skill(s): {', '.join(unknown)}")
        names = [n for n in names if n in args.skill]

    backup_base = args.backup_dir or expand(config.get("sync", {}).get("backup_dir", DEFAULT_BACKUP))
    stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    report: dict[str, object] = {"version": version, "mode": "apply" if args.apply else "dry-run", "targets": [], "errors": []}
    errors: list[str] = report["errors"]  # type: ignore[assignment]
    if is_inside(backup_base, REPO_ROOT):
        errors.append(f"backup directory must be outside the repository: {backup_base}")

    for target, dest_root in resolve_targets(args, config):
        entry: dict[str, object] = {"target": target, "dest": str(dest_root)}
        report["targets"].append(entry)  # type: ignore[union-attr]
        if is_inside(dest_root, REPO_ROOT):
            errors.append(f"destination must be outside the repository: {dest_root}")
            continue
        plans = [plan_skill(n, skills_root / n, dest_root, version, args.adopt, args.diff) for n in names]
        entry["skills"] = plans
        blocked = [p for p in plans if p["state"] in {"unmanaged", "conflict"}]
        for plan in blocked:
            errors.append(f"{target}/{plan['name']}: {plan['state']}: {plan.get('reason', '')}")

    # Apply only after every target planned cleanly, so a blocked target never leaves a partial sync.
    if args.apply and not errors:
        for entry in report["targets"]:  # type: ignore[union-attr]
            dest_root = Path(entry["dest"])
            backup_root = backup_base / stamp / entry["target"]
            for plan in entry["skills"]:
                if plan["state"] in {"new", "update", "unmanaged-adopt"}:
                    plan["backup"] = install(str(plan["name"]), skills_root / str(plan["name"]), dest_root, version, backup_root)
                    plan["result"] = "installed"

    if args.apply and errors:
        report["mode"] = "blocked"
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 2 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
