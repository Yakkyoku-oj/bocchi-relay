"""Join an optional append-only review ledger to a scan without changing either source."""

from __future__ import annotations

from collections import defaultdict
import hashlib
import json
from pathlib import Path, PurePosixPath
import re


def fingerprint(candidate: dict) -> str:
    """Content identity excludes all line numbers, including nested locations."""
    evidence = {key: candidate[key] for key in ("kind", "section", "raw", "columns", "acceptance")}
    evidence["parents"] = [parent["content"] for parent in candidate["parents"]]
    canonical = json.dumps(evidence, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def reference(ref: dict) -> tuple[str, str]:
    if not isinstance(ref, dict):
        raise ValueError("expected source and fingerprint")
    source = ref.get("source")
    digest = ref.get("fingerprint")
    if not isinstance(source, str) or not isinstance(digest, str) or not re.fullmatch("[0-9a-f]{64}", digest):
        raise ValueError("expected source and SHA-256 fingerprint")
    path = PurePosixPath(source)
    if (len(path.parts) < 2 or path.is_absolute() or ".." in path.parts or path.as_posix() != source
            or any(char in source for char in ("\\", "\0", ":"))):
        raise ValueError("expected a relative source from the scan")
    return source, digest


def latest_entries(data: dict) -> list[dict]:
    if (not isinstance(data, dict) or type(data.get("version")) is not int or data["version"] != 1
            or not isinstance(data.get("entries"), list)):
        raise ValueError("expected review version 1 and an entries array")
    latest = {}
    for index, entry in enumerate(data["entries"], 1):
        if not isinstance(entry, dict) or not re.fullmatch(r"REQ-\d{2,}", str(entry.get("id"))):
            raise ValueError(f"entry {index}: expected an ID such as REQ-01")
        key = entry["id"]
        rev = entry.get("revision")
        if type(rev) is not int or rev != latest.get(key, {}).get("revision", 0) + 1:
            raise ValueError(f"{key}: revisions must start at 1 and increase by one")
        if entry.get("decision") not in ("accepted", "deferred", "excluded"):
            raise ValueError(f"{key}: unknown decision")
        if not isinstance(entry.get("reason"), str) or not entry["reason"].strip():
            raise ValueError(f"{key}: record the reason for this decision")
        refs = entry.get("sources")
        if not isinstance(refs, list) or not refs or len({reference(r) for r in refs}) != len(refs):
            raise ValueError(f"{key}: expected distinct reviewed sources")
        ids = entry.get("issues")
        if (not isinstance(ids, list) or not all(isinstance(i, str) and re.fullmatch(r"ISSUE-\d{4,}", i) for i in ids)
                or len(set(ids)) != len(ids) or (ids and entry["decision"] != "accepted")):
            raise ValueError(f"{key}: only accepted entries may link distinct Issue IDs")
        latest[key] = entry
    return list(latest.values())


def in_scope(source: str, targets: list[dict]) -> bool:
    # Compare path components, not string prefixes (planning/a versus planning/ab).
    path = Path(source)
    return any(path == Path(t["source"]) or (t["directory"] and path.is_relative_to(t["source"]))
               for t in targets)


def reconcile(report: dict, ledger: Path, issue_exists) -> None:
    """Never transfer a decision by proximity. Unmatched evidence stays available for review."""
    by_key = defaultdict(list)
    by_content = defaultdict(list)
    report["requirements"] = []
    for item in report["candidates"]:
        item.update(fingerprint=fingerprint(item), requirements=[], state="undecided")
        by_key[reference(item)].append(item)
        # Duplicate numbered steps can differ in their markers but say the same thing.
        context = (item["source"], tuple(item["section"]), tuple(p["content"] for p in item["parents"]))
        by_content[context, item["kind"], item["content"]].append(item)
    for group in by_content.values():
        if len(group) > 1:
            for item in group:
                item["state"] = "recheck"
    try:
        contents = ledger.read_text(encoding="utf-8-sig")
    except FileNotFoundError:
        return
    entries = latest_entries(json.loads(contents))
    files = set(report["files"])
    states = {}
    for entry in entries:
        sources = []
        for ref in entry["sources"]:
            source, digest = reference(ref)
            matches = by_key.get((source, digest), [])
            if not in_scope(source, report["targets"]):
                status = "out_of_scope"
            elif not report["complete"]:
                status = "unverified"
            elif not matches:
                status = "changed_or_removed" if source in files else "missing"
            elif len(matches) > 1 or matches[0]["state"] == "recheck":
                status = "duplicate"
            else:
                status = "matched"
            for item in matches:
                item["requirements"].append(entry["id"])
            sources.append({"source": source, "fingerprint": digest, "status": status,
                            "lines": [item["line_start"] for item in matches]})
        statuses = {ref["status"] for ref in sources}
        unknown = []
        if statuses == {"out_of_scope"}:
            state = "out_of_scope"
        else:
            unknown = [i for i in entry["issues"] if not issue_exists(i)]
            if unknown or statuses - {"matched", "out_of_scope"}:
                state = "recheck"
            elif "out_of_scope" in statuses:
                state = "partial"
            elif entry["decision"] == "accepted":
                state = "issued" if entry["issues"] else "accepted_unissued"
            else:
                state = entry["decision"]
        states[entry["id"]] = state
        report["requirements"].append({
            "id": entry["id"], "revision": entry["revision"], "decision": entry["decision"],
            "reason": entry["reason"], "issues": entry["issues"], "sources": sources,
            "state": state, "unknown_issues": unknown,
        })
    for item in report["candidates"]:
        decisions = {states[key] for key in item["requirements"]}
        if "recheck" in decisions:
            item["state"] = "recheck"
        elif len(decisions) == 1:
            item["state"] = decisions.pop()
        elif decisions:
            item["state"] = "mixed"
