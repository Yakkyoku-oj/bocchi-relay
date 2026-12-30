"""Build a self-contained local dashboard from a read-only audit and project data."""

from __future__ import annotations

import argparse
from collections import Counter
import datetime as dt
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
import tempfile
from urllib.parse import quote, unquote

SCRIPTS = Path(__file__).resolve().parent
SKILLS = SCRIPTS.parent.parent
STATUSES = ("open", "in_progress", "blocked", "done", "wont_do")
RISKS = {"storage", "permission", "recovery", "data-migration"}
REASONS = {*STATUSES, "missing", "cycle", "user_acceptance", "external", "decision", "dependency"}
ISSUE = re.compile(r"ISSUE-\d{4,}")
BUNDLE = re.compile(r"BUNDLE-\d{2,}")


def linked(path: Path) -> bool:
    try:
        info = path.lstat()
    except FileNotFoundError:
        return False
    return stat.S_ISLNK(info.st_mode) or bool(getattr(info, "st_file_attributes", 0)
                                              & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0))


def document_root(repo: Path) -> Path:
    for name in ("documents", "docs"):
        path = repo / name
        if linked(path):
            raise ValueError(f"linked document root: {name}")
        if path.exists():
            if not path.is_dir():
                raise ValueError(f"not a directory: {name}")
            return path
    raise ValueError("no documents/ or docs/ directory")


def sibling(skill: str, filename: str, *args) -> dict | None:
    """Ignore cwd, PYTHONPATH and user site packages. Never search the inspected project."""
    if SCRIPTS.name != "scripts" or SCRIPTS.parent.name != "repo-changelog-publish":
        return None
    folder = SKILLS / skill
    script = folder / "scripts" / filename
    if not script.is_file() or any(linked(p) for p in (folder, script.parent, script)):
        return None
    # Isolated mode also excludes the script directory. Add only the known sibling's scripts.
    bootstrap = ("import runpy,sys; sys.path.append(sys.argv.pop(1)); "
                 "sys.argv.pop(0); runpy.run_path(sys.argv[0],run_name='__main__')")
    result = subprocess.run(
        [sys.executable, "-I", "-B", "-S", "-X", "utf8", "-c", bootstrap, str(script.parent), str(script), *args],
        cwd=script.parent, capture_output=True, timeout=60,
    )
    if result.returncode:
        return None
    return json.loads(result.stdout)


def read_audit(repo: Path) -> dict | None:
    return sibling("execute-implementation-bundle", "audit_bundle.py", "--repo", str(repo), "--details")


def read_review(root: Path) -> dict | None:
    return sibling("document-issue-manager", "document_issue_manager.py", "scan", "--read-only",
                   "--documents", str(root), "--target", "planning")


def read_template() -> str:
    return (SCRIPTS / "dashboard.html").read_text(encoding="utf-8")


def plan_text(path: Path) -> tuple[str, str]:
    """Only document title and the first purpose paragraph, never the document body."""
    text = path.read_text(encoding="utf-8-sig")
    text = re.sub(r"\A---\r?\n.*?\n---(?:\n|$)", "", text, count=1, flags=re.S)
    text = re.sub(r"<!--.*?(?:-->|\Z)", "", text, flags=re.S)
    heading = re.search(r"^#\s+(.+)$", text, re.M)
    title = heading[1].strip() if heading else path.stem
    purpose = re.search(r"^##[ \t]+(?:目的|概要|purpose|overview)[ \t]*$", text, re.M | re.I)
    start = purpose.end() if purpose else (heading.end() if heading else 0)
    paragraph = []
    for line in text[start:].splitlines():
        line = line.strip()
        if line.startswith(("#", "|", "~~~", "\x60\x60\x60", ">", "<")) or (not line and paragraph):
            break
        if line:
            paragraph.append(line)
    return title, " ".join(paragraph)[:240]


def plans_in(root: Path, output: Path, warnings: list[str]) -> dict:
    found = {}
    planning = root / "planning"
    if linked(planning):
        warnings.append("リンクされた planning を除外しました。")
        return found
    if not planning.is_dir():
        warnings.append("planning ディレクトリがありません。")
        return found

    def visit(folder):
        try:
            children = sorted(folder.iterdir(), key=lambda p: p.name.casefold())
        except OSError:
            warnings.append("読み取れない計画書フォルダーがあります。")
            return
        for path in children:
            if linked(path):
                warnings.append("計画書のリンク先を走査対象から除外しました。")
                continue
            if path.is_dir():
                visit(path)
            elif path.suffix.lower() in (".md", ".txt") and path.is_file():
                try:
                    title, purpose = plan_text(path)
                except (OSError, UnicodeError):
                    title, purpose = path.stem, ""
                    warnings.append("本文を読み取れない計画書があります。")
                try:
                    href = quote(Path(os.path.relpath(path, output.parent)).as_posix(), safe="/")
                except ValueError:
                    href = None
                    warnings.append("出力先から相対リンクを作成できません。")
                found[path.relative_to(root.parent)] = {
                    "id": f"PLAN-{len(found) + 1:03d}", "title": title, "purpose": purpose,
                    "href": href, "issues": [], "bundles": [], "unissued": [], "requirements": [],
                    "state": "未確認",
                }

    visit(planning)
    return found


def source_path(value: str, root: Path) -> Path | None:
    """Match only previously enumerated plans. Never open a document-supplied location."""
    ref = unquote(value.partition("#")[0]).replace("\\", "/")
    if ref.startswith("../planning/"):
        ref = ref[3:]
    path = Path(ref)
    if path.anchor or ".." in path.parts or ":" in ref or "\0" in ref:
        return None
    return Path(root.name) / path if ref.startswith("planning/") else path


def identifiers(values, pattern):
    if not isinstance(values, list) or any(not pattern.fullmatch(v) for v in values):
        raise ValueError("invalid identifiers")
    return values


def audit_rows(raw: dict, root: Path) -> tuple[dict, dict]:
    if raw["errors"] or Path(raw["document_root"]) != root:
        raise ValueError("audit failed")
    issues, bundles = {}, {}
    for row in raw["details"]["issues"]:
        key = row["id"]
        if (not ISSUE.fullmatch(key) or key in issues or not isinstance(row["source"], list)
                or not all(isinstance(ref, str) for ref in row["source"])
                or type(row["ready"]) is not bool):
            raise ValueError("invalid Issue")
        deps = identifiers(row["depends_on"], ISSUE)
        issues[key] = {
            "id": key, "title": row["title"].removeprefix(key).strip(), "priority": row["priority"],
            "status": row["status"] if row["status"] in STATUSES else "unknown",
            "bundles": identifiers(row["bundles"], BUNDLE), "depends_on": deps, "plans": [],
            "unmet": {k: v if v in REASONS else "unknown" for k, v in row["unmet_dependency_reasons"].items()
                      if k in deps},
            "blocked_reason": row["blocked_reason"] if row["blocked_reason"] in REASONS else "",
            "confirmation_steps": row["confirmation_steps"], "expected_result": row["expected_result"],
            "ready": row["ready"], "unknown_source": False,
        }
    for row in raw["details"]["bundles"]:
        key = row["id"]
        members = identifiers([i["id"] for i in row["members"]], ISSUE)
        if (not BUNDLE.fullmatch(key) or key in bundles or not row["membership_valid"] or not members
                or len(members) != row["total"] or any(issues[i]["bundles"] != [key] for i in members)
                or row["next_ready"] not in [None, *members]
                or any(type(row[f]) is not bool for f in ("complete", "ready_for_handoff"))):
            raise ValueError("invalid Bundle")
        bundles[key] = {
            "id": key, "title": row["title"].removeprefix(key).strip(), "members": members,
            "purpose": row["purpose"], "risk": [risk for risk in row["risk"] if risk in RISKS],
            "risk_known": row["risk_status"] == "valid", "complete": row["complete"],
            "ready_for_handoff": row["ready_for_handoff"], "done": row["done"], "total": row["total"],
            "next_ready": row["next_ready"], "states": dict(Counter(issues[i]["status"] for i in members)),
        }
    if (len(issues) != raw["issue_count"] or len(bundles) != raw["bundle_count"]
            or Counter(i for b in bundles.values() for i in b["members"]) != Counter(issues.keys())
            or raw["next_ready_bundle"] not in [None, *bundles]
            or raw["bundles_complete"] != sum(b["complete"] for b in bundles.values())):
        raise ValueError("inconsistent summary")
    return issues, bundles


def associate(root, plans, issues, raw, warnings):
    for row in raw["details"]["issues"]:
        issue = issues[row["id"]]
        for ref in row["source"]:
            plan = plans.get(source_path(ref, root))
            if plan is None:
                issue["unknown_source"] = True
            elif issue["id"] not in plan["issues"]:
                plan["issues"].append(issue["id"])

    ledger = root / "issues/_candidates/requirements.json"
    if ledger.is_file():
        try:
            review = read_review(root)
            if not review or not review["complete"]:
                raise ValueError("review unavailable")
            for entry in review["requirements"]:
                for ref in entry["sources"]:
                    plan = plans.get(source_path(ref["source"], root))
                    if not plan:
                        warnings.append("対応表に参照先が不明な計画書があります。")
                        continue
                    if entry["state"] in ("recheck", "partial", "out_of_scope"):
                        plan["state"] = "再確認"
                        continue
                    if entry["id"] not in plan["requirements"]:
                        plan["requirements"].append(entry["id"])
                    if entry["state"] == "accepted_unissued" and entry["id"] not in plan["unissued"]:
                        plan["unissued"].append(entry["id"])
                    for key in entry["issues"]:
                        if key in issues and key not in plan["issues"]:
                            plan["issues"].append(key)
        except (OSError, ValueError, KeyError, TypeError, RuntimeError, subprocess.SubprocessError):
            warnings.append("要件対応表を照合できません。Issue の参照元のみを使用しています。")
            for plan in plans.values():
                plan["state"] = "再確認"
    for plan in plans.values():
        for key in plan["issues"]:
            issues[key]["plans"].append(plan["id"])
            for bundle in issues[key]["bundles"]:
                if bundle not in plan["bundles"]:
                    plan["bundles"].append(bundle)
        if plan["state"] != "再確認":
            plan["state"] = ("未起票" if plan["unissued"] else "起票済み" if plan["issues"] else
                             "判断済み" if plan["requirements"] else "未対応")
    for row in issues.values():
        if not row["plans"]:
            row["unknown_source"] = True


def collect(repo: Path, output: Path) -> dict:
    root = document_root(repo)
    warnings = []
    plans = plans_in(root, output, warnings)
    data = {"project": repo.name, "root": root.name, "generated": dt.datetime.now().astimezone().isoformat(timespec="minutes"),
            "plans": list(plans.values()), "verified": False, "next_bundle": None, "warnings": warnings,
            "issues": [], "bundles": [], "queue": [],
            "counts": {"plans": len(plans), **{k: None for k in (*STATUSES, "issues", "bundles", "complete", "acceptance")}}}
    try:
        ledger = root / "issues"
        if not ledger.is_dir() or linked(ledger):
            raise ValueError("no safe ledger")
        for folder in (ledger, ledger / "bundles", ledger / "_candidates"):
            if linked(folder) or (folder.is_dir() and any(linked(path) for path in folder.iterdir())):
                raise ValueError("linked ledger")
        raw = read_audit(repo)
        if not raw:
            raise ValueError("no audit")
        issues, bundles = audit_rows(raw, root)
        queue = [q["id"] for q in raw["acceptance_queue"]]
        if set(queue) != {i for i, r in issues.items() if r["blocked_reason"] == "user_acceptance"}:
            raise ValueError("incomplete queue")
        counts = {key: raw["status_counts"][key] for key in STATUSES}
        if any(counts[key] != sum(r["status"] == key for r in issues.values()) for key in STATUSES):
            raise ValueError("inconsistent Issue count")
        for message in raw["warnings"]:
            warnings.append(str(message))
        associate(root, plans, issues, raw, warnings)
        data.update(verified=True, issues=list(issues.values()), bundles=list(bundles.values()),
                    queue=queue, next_bundle=raw["next_ready_bundle"])
        data["counts"].update(counts, issues=len(issues), bundles=len(bundles),
                              complete=raw["bundles_complete"], acceptance=len(queue))
    except (OSError, ValueError, TypeError, KeyError, AttributeError, RuntimeError, subprocess.SubprocessError):
        warnings.append("監査明細を取得できません。監査スキルの版と台帳のエラーを確認してください。")
    return data


# Only bounded display fields leave the collector. Never export raw audit rows, log bodies or paths.
PRIVATE = re.compile(
    r"[<>]|(?:https?|file|javascript|data|vbscript):|[a-z]:[\\/]|\\\\|//|"
    r"(?:^|[\s(=:])/(?:[^/\s]+/)|(?:^|/)(?:users|home)/|[\w.+-]+@[\w.-]+\.\w+|"
    r"(?:password|passwd|secret|api[-_ ]?key|token|authorization|cookie|credential|パスワード)"
    r"""["']?\s*[:=]|(?:bearer|basic)\s+\S+|(?:gh[pousr]_|github_pat_|sk-|AKIA|eyJ)[\w.-]{6,}|"""
    r"BEGIN [\w ]*PRIVATE KEY|\b(?:DEBUG|TRACE|INFO|WARN|ERROR|FATAL)\b|Traceback \(|"
    r"\d{4}-\d\d-\d\d[T ]\d{2}:\d\d|[\x00-\x08\x0b-\x1f\u202a-\u202e\u2066-\u2069]", re.I,
)


def display(value):
    if isinstance(value, list):
        return [display(v) for v in value]
    if isinstance(value, dict):
        return {k: display(v) for k, v in value.items()}
    if isinstance(value, str):
        if PRIVATE.search(unquote(value)):
            return "（省略）"
        return value.strip()[:360]
    return value


def public_data(data: dict) -> dict:
    clean = display(data)
    clean["generated"] = data["generated"]
    for plan, original in zip(clean["plans"], data["plans"]):
        # Use only the computed relative path. No protocol, absolute path or Markdown URL.
        href = original["href"]
        if href and (PRIVATE.search(unquote(href)) or href.startswith("/") or ":" in unquote(href)):
            href = None
            clean["warnings"].append("安全のため一部の原文リンクを省略しました。")
        plan["href"] = href
    return clean


MARKER = "<!doctype html>\n<!-- bocchi-for-loop dashboard -->\n"
TOKEN = "@@BOCCHI_DATA@@"


def output_path(repo: Path, output: Path | None) -> Path:
    doc = document_root(repo)
    path = repo / output if output else doc / "dashboard/index.html"
    if (".." in path.parts or path.suffix.lower() != ".html"
            or any(p.lower() == ".git" or ":" in p for p in path.parts[1:])
            or any(linked(p) for p in [path, *path.parents])):
        raise ValueError("expected a local .html path without links or traversal")
    for name in ("docs", "documents"):
        for directory in ("issues", "planning", "changelogs"):
            if path.is_relative_to(repo / name / directory):
                raise ValueError("output would write to project documents")
    if path.exists():
        if not path.is_file() or path.stat().st_nlink != 1:
            raise ValueError("expected an unlinked output file")
        with path.open(encoding="utf-8") as old:
            if old.read(len(MARKER)) != MARKER:
                raise ValueError("refusing to overwrite unrelated HTML")
    return path


def render(data: dict) -> str:
    template = read_template()
    if (not template.startswith(MARKER) or not template.rstrip().endswith("</html>")
            or template.count(TOKEN) != 1 or f'id="dashboard-data">{TOKEN}</script>' not in template):
        raise ValueError("incomplete dashboard template")
    payload = json.dumps(data, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
    payload = payload.replace("&", "\\u0026").replace("<", "\\u003c").replace(">", "\\u003e")
    return template.replace(TOKEN, payload)


def revision(path: Path):
    # An antivirus scan or our own marker check may update access time on Windows.
    try:
        info = path.stat()
    except FileNotFoundError:
        return None
    return info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns


def generate(repo: Path, output: Path | None = None) -> dict:
    repo = repo.resolve(strict=True)
    path = output_path(repo, output)
    previous = revision(path)
    data = public_data(collect(repo, path))
    content = render(data).encode("utf-8")
    path.parent.mkdir(parents=True, exist_ok=True)
    handle = tempfile.NamedTemporaryFile(dir=path.parent, delete=False)
    temp = Path(handle.name)
    try:
        with handle:
            handle.write(content)
        if temp.read_bytes() != content:
            raise OSError("incomplete dashboard write")
        output_path(repo, output)
        if revision(path) != previous:
            raise OSError("dashboard changed during generation")
        os.replace(temp, path)
    finally:
        temp.unlink(missing_ok=True)
    return {"output": str(path), "verified": data["verified"], "counts": data["counts"], "warnings": data["warnings"]}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--output", type=Path, help="HTML file, relative to --repo or absolute")
    args = parser.parse_args()
    try:
        result = generate(args.repo, args.output)
    except (OSError, ValueError) as error:
        print(f"dashboard: {error}", file=sys.stderr)
        return 1
    sys.stdout.buffer.write((json.dumps(result, ensure_ascii=False) + "\n").encode("utf-8"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
