"""Markdown subset shared by the independently installed initializer and audit."""

import re
from collections.abc import Iterator
from pathlib import Path
from urllib.parse import unquote

MEMBER_LINE = re.compile(r"^ {0,3}\d+\.[ \t]+\[(ISSUE-\d{4,})\]\(([^)]*)\)")
RISK_LINE = re.compile(r"^ {0,3}(?:Risk|リスク区分)[ \t]*[:：][ \t]*(.*)$")


def numbered_lines(text: str) -> Iterator[tuple[int, str]]:
    """Skip fenced/indented code and comments, including example Issue links."""
    fence = ""
    in_comment = False
    for number, line in enumerate(text.splitlines(), 1):
        if fence:
            if line.strip().startswith(fence) and not line.strip().strip(fence[0]):
                fence = ""
            continue
        if in_comment:
            in_comment = "-->" not in line
            continue
        if line.startswith(("    ", "\t")):
            continue
        opening = re.match(r"^ {0,3}(~{3,}|`{3,})", line)
        if opening:
            fence = opening[1]
            continue
        if "<!--" in line:
            line, _, tail = line.partition("<!--")
            in_comment = "-->" not in tail
        yield number, line


def visible_lines(text: str) -> Iterator[str]:
    for _, line in numbered_lines(text):
        yield line


def identity_problem(path: Path, text: str, identifier: str) -> str:
    header = text.partition("\n---\n")[0]
    rows = [n for n, line in enumerate(header.splitlines(), 1) if re.match(r"^id\s*:", line)]
    if len(rows) != 1:
        return f"{path.name}: expected one frontmatter id, found {len(rows)}"
    if path.name != f"{identifier}.md" or path.is_symlink():
        return f"{path.name}:{rows[0]}: expected regular file {identifier}.md for id {identifier}"
    return ""


def member_target(raw: str, identifier: str) -> bool:
    # Require the sibling Issue file. Never follow a link to an arbitrary destination.
    link = re.fullmatch(r'\s*(?:<([^<>]+)>|([^\s<>]+))(?:\s+"[^"]*")?\s*', raw)
    if not link:
        return False
    target = unquote((link[1] or link[2]).split("#", 1)[0]).replace("\\", "/")
    return bool(re.fullmatch(r"(?:\./)*\.\./(?:\./)*" + re.escape(identifier) + r"\.md", target))


def bundle_fields(text: str, path: Path | None = None,
                  errors: list[str] | None = None) -> tuple[tuple[str, ...], list[str]]:
    members = []
    risk_lines = []
    in_issues = False
    for number, line in numbered_lines(text):
        if re.match(r"^ {0,3}#{1,6}(?:\s|$)", line):
            in_issues = bool(re.fullmatch(r"##\s+Issues(?:\s+#+)?", line.strip(), re.IGNORECASE))
        elif risk := RISK_LINE.match(line):
            risk_lines.append(risk[1])
        elif in_issues and (member := MEMBER_LINE.match(line)):
            members.append(member[1])
            if errors is not None and path is not None and not member_target(member[2], member[1]):
                errors.append(f"{path.name}:{number}: {member[1]} link must target ../{member[1]}.md")
    return tuple(members), risk_lines
