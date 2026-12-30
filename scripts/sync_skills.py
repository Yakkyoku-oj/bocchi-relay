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
import os
import shutil
import stat
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bocchi_config import REPO_ROOT, expand, is_inside, load_config, read_version  # noqa: E402
from check_public import scan_report  # noqa: E402
from shared_files import check_path, shared_bytes  # noqa: E402
from standalone import DASHBOARD_INPUTS, PUBLISH, build  # noqa: E402

MARKER = ".bocchi-for-loop.json"
SOURCE_ID = "bocchi-for-loop"
IGNORED_PARTS = {"__pycache__"}
IGNORED_SUFFIXES = {".pyc", ".pyo"}
DEFAULT_DIRS = {"codex": "~/.codex/skills", "claude": "~/.claude/skills"}
DEFAULT_BACKUP = "~/.config/bocchi-for-loop/backups"

# Relative files in addition to SKILL.md and the canonical copies from shared_files.
# A checkout and an archive ship the same set, independent of local Git ignores.
ASSETS = {
    "document-issue-manager": (
        "agents/openai.yaml", "references/boundary-review.md", "scripts/candidate_parser.py",
        "scripts/candidate_review.py", "scripts/document_issue_manager.py"),
    "execute-implementation-bundle": (
        "agents/openai.yaml", "references/acceptance-resume.md", "references/agent-claude-code.md",
        "references/agent-codex.md", "references/assignments.md", "references/delegation.md",
        "scripts/audit_bundle.py", "scripts/plan_delegation.py"),
    "git-privacy-signing": (
        "agents/openai.yaml", "scripts/check_migration.py", "scripts/inspect_identity.py",
        "scripts/verify_history.py"),
    "implementation-governance-init": (
        "agents/openai.yaml", "scripts/initialize_governance.py", "scripts/migrate_to_v1.py"),
    "repo-changelog-publish": (
        "agents/openai.yaml", "references/git-trust.md", "scripts/dashboard.html",
        "scripts/generate_dashboard.py"),
}


def skill_files(root: Path) -> dict[str, bytes]:
    """Inventory an existing installation, including local additions for backup checks."""
    files = {}
    if not root.is_dir():
        return files

    def visit(folder):
        for path in folder.iterdir():
            if linked(path):
                raise OSError("linked installation entry")
            rel = path.relative_to(root).as_posix()
            if path.is_dir():
                if path.name not in IGNORED_PARTS:
                    visit(path)
            elif rel != MARKER and path.suffix not in IGNORED_SUFFIXES:
                if not path.is_file():
                    raise OSError("unsupported installation entry")
                files[rel] = path.read_bytes()

    visit(root)
    return files


def validate_files(root: Path, packages: dict[str, dict[str, bytes]], forbidden: list[str]) -> None:
    planned = {f"skills/{name}/{rel}": data for name, files in packages.items() for rel, data in files.items()}
    result = scan_report(root, forbidden, planned=planned)
    if result["findings"] or result["coverage"]["checked"] != len(planned) or not result["enumeration_complete"]:
        raise ValueError("public check failed")


def distribution(root: Path, names: list[str], forbidden: list[str] | None = None) -> dict[str, dict[str, bytes]]:
    """Snapshot once for the plan, diff and verification across all targets."""
    overrides = {name: {} for name in names}
    for path, data in shared_bytes(root, names).items():
        overrides[path.parts[1]][Path(*path.parts[2:]).as_posix()] = data
    for name, files in overrides.items():
        for rel in ("SKILL.md", *ASSETS[name]):
            if rel in files:
                raise ValueError("duplicate distribution entry")
            path = Path("skills", name, rel)
            check_path(root, path)
            files[rel] = (root / path).read_bytes()
    # A publish-only installation needs the same read-only logic as a full one.
    # Snapshot just those registered inputs, without installing the other skills.
    sources = overrides.copy()
    if PUBLISH in names:
        for owner, modules in DASHBOARD_INPUTS.items():
            if owner in sources:
                continue
            sources[owner] = {}
            for module in modules:
                rel = f"scripts/{module}.py"
                if module == "bocchi_markdown" and "implementation-governance-init" in overrides:
                    data = overrides["implementation-governance-init"][rel]
                else:
                    path = Path("skills", owner, rel)
                    check_path(root, path)
                    data = (root / path).read_bytes()
                sources[owner][rel] = data
    validate_files(root, sources, forbidden or [])
    build(sources)
    validate_files(root, overrides, forbidden or [])
    return overrides


def read_marker(skill_dir: Path) -> dict | None:
    marker = skill_dir / MARKER
    if not marker.is_file():
        return None
    try:
        data = json.loads(marker.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {"source": "<invalid>"}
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


def workspace(dest: Path) -> Path:
    return dest.with_name(f".{dest.name}.bocchi-staging")


def linked(path: Path) -> bool:
    try:
        info = path.lstat()
    except FileNotFoundError:
        return False
    return stat.S_ISLNK(info.st_mode) or bool(
        getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
    )


def recovery(work: Path) -> dict:
    return {"workspace": str(work), "previous": str(work / "previous"),
            "instructions": "Stop sync, preserve both locations and follow documents/guides/maintenance.md"}


def plan_skill(name: str, new: dict[str, bytes], dest_root: Path, version: str,
               adopt: bool, with_diff: bool, forbidden: list[str] | None = None) -> dict:
    dest = dest_root / name
    entry: dict[str, object] = {"name": name, "dest": str(dest)}
    work = workspace(dest)
    if os.path.lexists(work):
        entry.update(state="conflict", reason="existing workspace; check recovery before retry",
                     recovery=recovery(work))
        return entry
    if linked(dest):
        entry.update(state="conflict", reason="linked destination")
        return entry
    if dest.exists() and not dest.is_dir():
        entry["state"] = "conflict"
        entry["reason"] = "destination exists and is not a directory"
        return entry
    marker_path = dest / MARKER
    if linked(marker_path) or (marker_path.exists() and not marker_path.is_file()):
        entry.update(state="conflict", reason="invalid management marker")
        return entry
    old = skill_files(dest)
    try:
        validate_files(REPO_ROOT, {name: old}, forbidden or [])
    except ValueError:
        entry.update(state="conflict", reason="check existing files locally before comparing")
        return entry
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
        entry["reason"] = "owned by another source"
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


def move_into_empty(src: Path, dest: Path) -> None:
    # On POSIX rename can silently replace an empty directory.
    if os.path.lexists(dest):
        raise FileExistsError(f"destination occupied: {dest}")
    src.rename(dest)


def rollback(dest: Path, work_id: os.stat_result, old_id: os.stat_result | None,
             new_id: os.stat_result | None) -> str:
    """Inspect actual paths: an interrupt can arrive just after either rename."""
    work = workspace(dest)
    new, previous = work / "new", work / "previous"
    if not os.path.samestat(work.lstat(), work_id):
        raise OSError("workspace changed")
    if new_id and os.path.lexists(dest) and os.path.samestat(dest.lstat(), new_id):
        move_into_empty(dest, new)
    result = "failed"
    if os.path.lexists(previous):
        if not old_id or not os.path.samestat(previous.lstat(), old_id):
            raise OSError("unrecognized previous directory")
        move_into_empty(previous, dest)
        result = "restored"
    if old_id and not os.path.samestat(dest.lstat(), old_id):
        raise OSError("previous installation not in place")
    if new_id and new.exists() and os.path.samestat(new.lstat(), new_id):
        shutil.rmtree(new)
    work.rmdir()
    return result


def write_planned(new: Path, contents: dict[str, bytes]) -> None:
    """Only create the validated files. Never walk the source again during apply."""
    for rel, data in contents.items():
        path = new / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as stream:
            stream.write(data)


def install(name: str, source: Path, dest_root: Path, version: str, backup_root: Path | None,
            *, plan: dict | None = None, contents: dict[str, bytes] | None = None) -> str | None:
    """Switch one skill. A surviving workspace blocks automatic retries."""
    dest = dest_root / name
    work = workspace(dest)
    new, previous = work / "new", work / "previous"
    if contents is None:
        contents = distribution(source.parent.parent, [name])[name]
    if plan is None:
        plan = plan_skill(name, contents, dest_root, version, False, False)
    plan["result"] = "failed"
    state = plan["state"]
    updating = state != "new"
    old_id = dest.lstat() if updating else None
    old_marker = read_marker(dest)
    current = plan_skill(name, contents, dest_root, version, state == "unmanaged-adopt", False)
    if state not in {"new", "update", "unmanaged-adopt"} or current["state"] != state:
        raise OSError("destination changed since planning; inspect and replan")
    expected = {"source": SOURCE_ID, "version": version}
    dest_root.mkdir(parents=True, exist_ok=True)
    work.mkdir()  # Exclusive claim. Never clean up a prior attempt or another writer.
    work_id = work.stat()
    new_id = None
    try:
        if updating:
            if backup_root is None:
                raise OSError("an update requires a backup directory")
            backup = backup_root / name
            partial = backup_root / f".{name}.partial"
            shutil.copytree(dest, partial, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
            move_into_empty(partial, backup)
            plan["backup"] = str(backup)
        new.mkdir()
        new_id = new.stat()
        write_planned(new, contents)
        (new / MARKER).write_text(json.dumps(expected, indent=2) + "\n", encoding="utf-8")
        if "SKILL.md" not in contents or skill_files(new) != contents or read_marker(new) != expected:
            raise OSError("staged skill verification failed")
        if updating:
            if (not os.path.samestat(dest.lstat(), old_id) or linked(dest / MARKER)
                    or read_marker(dest) != old_marker or read_marker(backup) != old_marker
                    or skill_files(dest) != skill_files(backup)):
                raise OSError("destination changed during preparation")
            move_into_empty(dest, previous)
        move_into_empty(new, dest)
        if (not os.path.samestat(dest.lstat(), new_id)
                or skill_files(dest) != contents or read_marker(dest) != expected):
            raise OSError("installed skill verification failed")
    except (OSError, KeyboardInterrupt) as failure:
        try:
            plan["result"] = rollback(dest, work_id, old_id, new_id)
        except (OSError, KeyboardInterrupt) as recovery_error:
            plan.update(result="manual", recovery=recovery(work))
            raise OSError(f"{failure}; recovery incomplete: {recovery_error}") from failure
        raise

    # Once verified, a cleanup error must never roll back to a partly removed tree.
    plan["result"] = "installed"
    try:
        if not os.path.samestat(work.lstat(), work_id):
            raise OSError("workspace changed")
        if updating:
            if not os.path.samestat(previous.lstat(), old_id):
                raise OSError("previous directory changed")
            shutil.rmtree(previous)
        work.rmdir()
    except (OSError, KeyboardInterrupt):
        plan["recovery"] = recovery(work)
        raise
    return plan.get("backup")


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


def target_identity(path: Path) -> tuple[int, int, Path]:
    """Identify the nearest existing ancestor and the OS-normalized missing suffix."""
    path = path.resolve()
    current = path
    while True:
        try:
            info = current.stat()
        except FileNotFoundError:
            if current == current.parent:
                raise
            current = current.parent
            continue
        if not stat.S_ISDIR(info.st_mode):
            raise NotADirectoryError("target must be a directory")
        return info.st_dev, info.st_ino, path.relative_to(current)


def check_targets(targets: list[tuple[str, Path]]) -> None:
    seen = {}
    for name, path in targets:
        key = target_identity(path)
        if key in seen:
            raise ValueError(f"duplicate destination for {seen[key]} and {name}; select one or use separate directories")
        seen[key] = name


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--target", choices=["codex", "claude", "all"], action="append",
                        help="default: sync.targets in the user config, else codex")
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
    names = sorted(ASSETS)
    if args.skill:
        unknown = sorted(set(args.skill) - set(names))
        if unknown:
            raise SystemExit("unknown skill(s): select a registered skill")
        names = [n for n in names if n in args.skill]

    backup_base = args.backup_dir or expand(config.get("sync", {}).get("backup_dir", DEFAULT_BACKUP))
    stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    report: dict[str, object] = {"version": version, "mode": "apply" if args.apply else "dry-run", "targets": [], "errors": []}
    errors: list[str] = report["errors"]  # type: ignore[assignment]
    targets = []
    try:
        if args.target and len(args.target) > 1:
            raise ValueError(f"repeated --target ({', '.join(args.target)}); specify once or use --target all")
        args.target = args.target[0] if args.target else None
        targets = resolve_targets(args, config)
        check_targets(targets)
        if is_inside(backup_base, REPO_ROOT):
            raise ValueError("backup directory must be outside the repository")
    except ValueError as error:
        errors.append(str(error))
        targets = []
    except (OSError, RuntimeError):
        errors.append("cannot resolve destinations; check directory names, links and permissions")
        targets = []
    try:
        forbidden = config.get("public_check", {}).get("forbidden", [])
        packages = distribution(REPO_ROOT, names, forbidden)
    except (OSError, ValueError):
        errors.append("cannot prepare skill files: check required assets, links, standalone build and public check locally")
        targets = []
    roots = [backup_base, *(path for _, path in targets)]
    for target, dest_root in targets:
        entry: dict[str, object] = {"target": target, "dest": str(dest_root)}
        report["targets"].append(entry)  # type: ignore[union-attr]
        if is_inside(dest_root, REPO_ROOT):
            errors.append(f"destination must be outside the repository: {dest_root}")
            continue
        plans = []
        for name in names:
            dest = dest_root / name
            try:
                if any(is_inside(root, area) for area in (dest, workspace(dest)) for root in roots):
                    raise OSError("backup or target overlaps an installation or recovery directory")
                plans.append(plan_skill(name, packages[name], dest_root, version, args.adopt, args.diff, forbidden))
            except (OSError, RuntimeError):
                plans.append({"name": name, "dest": str(dest), "state": "conflict",
                              "reason": "check installation paths, overlap, links and access locally"})
        entry["skills"] = plans
        blocked = [p for p in plans if p["state"] in {"unmanaged", "conflict"}]
        for plan in blocked:
            errors.append(f"{target}/{plan['name']}: {plan['state']}: {plan.get('reason', '')}")

    # Apply only after every target planned cleanly, so a blocked target never leaves a partial sync.
    if args.apply and errors:
        report["mode"] = "blocked"
    elif args.apply:
        for entry in report["targets"]:  # type: ignore[union-attr]
            dest_root = Path(entry["dest"])
            backup_root = backup_base / stamp / entry["target"]
            for plan in entry["skills"]:
                if plan["state"] in {"new", "update", "unmanaged-adopt"}:
                    if errors:
                        plan["result"] = "not_attempted"
                        continue
                    name = plan["name"]
                    try:
                        plan["backup"] = install(name, skills_root / name, dest_root, version,
                                                 backup_root, plan=plan, contents=packages[name])
                    except (OSError, KeyboardInterrupt) as error:
                        plan.setdefault("result", "failed")
                        errors.append(f"{entry['target']}/{name}: {error or 'interrupted'}")
                        report["mode"] = "failed"
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 2 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
