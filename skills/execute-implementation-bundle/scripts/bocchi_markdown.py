"""Markdown subset shared by the independently installed initializer and audit."""

import re
from collections.abc import Iterator

MEMBER_LINE = re.compile(r"^ {0,3}\d+\.[ \t]+\[(ISSUE-\d{4,})\]\([^)]+\)")
RISK_LINE = re.compile(r"^ {0,3}(?:Risk|リスク区分)[ \t]*[:：][ \t]*(.*)$")


def visible_lines(text: str) -> Iterator[str]:
    """Skip fenced/indented code and comments, including example Issue links."""
    fence = ""
    in_comment = False
    for line in text.splitlines():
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
        yield line


def bundle_fields(text: str) -> tuple[tuple[str, ...], list[str]]:
    members = []
    risk_lines = []
    in_issues = False
    for line in visible_lines(text):
        if re.match(r"^ {0,3}#{1,6}(?:\s|$)", line):
            in_issues = bool(re.fullmatch(r"##\s+Issues(?:\s+#+)?", line.strip(), re.IGNORECASE))
        elif risk := RISK_LINE.match(line):
            risk_lines.append(risk[1])
        elif in_issues and (member := MEMBER_LINE.match(line)):
            members.append(member[1])
    return tuple(members), risk_lines
