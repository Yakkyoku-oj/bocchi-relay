"""Extract review candidates from a conservative Markdown subset and UTF-8 text."""

from __future__ import annotations

import re

HEADING = re.compile(r"^ {0,3}(#{1,6})[ \t]+(.+?)\s*$")
ITEM = re.compile(r"^(\s*)([-*+]|\d+[.)、])[ \t]+(?:\[[ xX]\][ \t]+)?(.*)")
FENCE = re.compile(r"^\s*(~{3,}|\x60{3,})")
EXAMPLE = re.compile(r"^(?:目次|例示?|例文|使用例|記入例|実装例|サンプル|examples?|sample|table of contents|toc)(?:$|[\s:：　(（])", re.I)
ACCEPTANCE = re.compile(r"^(?:受け?入れ?条件|受入基準|完了条件|合格条件|期待結果|期待値|判定基準|acceptance(?: criteria)?|done criteria|expected(?: result)?)$", re.I)
SEPARATOR = re.compile(r"(?:-{3,}|_{3,}|\*{3,})$")


def cells(line: str) -> list[str]:
    """A backslash quotes a pipe. Retain other escapes and empty cells."""
    row = line.strip()
    if "|" not in row:
        return []
    values = [""]
    escaped = False
    for char in row:
        if escaped:
            values[-1] += char if char == "|" else "\\" + char
            escaped = False
        elif char == "\\":
            escaped = True
        elif char == "|":
            values.append("")
        else:
            values[-1] += char
    if escaped:
        values[-1] += "\\"
    if len(values) == 1:
        return []
    if values[0] == "":
        values.pop(0)
    if values and values[-1] == "":
        values.pop()
    return [cell.strip() for cell in values]


def visible(lines: list[str], error) -> list[str]:
    """Mask non-requirements without moving source line numbers."""
    result = [""] * len(lines)
    fence = ""
    comment = False
    skipped_level = 0
    example_indent = None
    for index, line in enumerate(lines):
        body = line.strip()
        if fence:
            if body.startswith(fence) and not body.strip(fence[0]):
                fence = ""
            continue
        if comment:
            comment = "-->" not in line
            continue
        if opening := FENCE.match(line):
            fence = opening[1]
            opened_at = index
            continue
        if "<!--" in line:
            line, _, tail = line.partition("<!--")
            if "-->" in tail:
                line += tail.partition("-->")[2]
            else:
                comment = True
                opened_at = index
        if heading := HEADING.match(line):
            if skipped_level and len(heading[1]) <= skipped_level:
                skipped_level = 0
            if not skipped_level and EXAMPLE.match(heading[2]):
                skipped_level = len(heading[1])
        if skipped_level or not line.strip() or line.lstrip().startswith(">"):
            continue
        indent = len(line) - len(line.lstrip())
        if example_indent is not None and indent > example_indent:
            continue
        example_indent = None
        item = ITEM.match(line)
        if EXAMPLE.match(item[3] if item else line.strip()):
            example_indent = indent
            continue
        if not SEPARATOR.fullmatch(line.strip()):
            result[index] = line
    if fence or comment:
        error(opened_at, "unclosed code fence" if fence else "unclosed HTML comment")
    return result


def parse_candidates(text: str, source: str, area: str, errors: list, task_heading) -> list[dict]:
    raw = text.splitlines()
    rows = []
    headings = []
    stack = []

    def error(index, reason):
        errors.append({"source": source, "line": index + 1, "reason": reason})

    lines = visible(raw, error)
    for index, line in enumerate(raw):
        if "\0" in line:
            error(index, "NUL byte in text document")
            lines[index] = ""

    def add(start, end, kind, content, columns=None, header=None):
        acceptance = [value for name, value in (columns or {}).items() if ACCEPTANCE.fullmatch(name) and value]
        label = re.split("[:：]", content, maxsplit=1)
        if not columns and len(label) == 2 and ACCEPTANCE.fullmatch(label[0].strip()):
            if label[1].strip():
                acceptance.append(label[1].strip())
        elif not columns and any(ACCEPTANCE.fullmatch(name) for _, name, _ in headings):
            acceptance.append(content)
        elif not columns and stack and ACCEPTANCE.fullmatch(stack[-1][1]["content"].rstrip(":：")):
            acceptance.append(content)
        title = " ".join(content.split())
        entry = {
            "source": source, "area": area, "line": str(start + 1), "line_start": start + 1,
            "line_end": end, "kind": kind, "title": title if len(title) <= 140 else title[:137] + "...",
            "content": content, "raw": "\n".join(raw[start:end]),
            "section": [name for _, name, _ in headings],
            "section_lines": [line for _, _, line in headings],
            "parents": [parent for _, parent in stack], "acceptance": acceptance,
            "columns": columns or {}, "table_header_line": header,
        }
        rows.append(entry)

    def table_at(index):
        if index + 1 >= len(lines) or "|" not in lines[index]:
            return False
        divider = cells(lines[index + 1])
        return bool(divider) and all(re.fullmatch(r":?-+:?", col) for col in divider)

    i = 0
    while i < len(lines):
        line = lines[i]
        if not line:
            i += 1
            continue
        indent = len(line[:len(line) - len(line.lstrip())].expandtabs(4))
        while stack and indent <= stack[-1][0]:
            stack.pop()
        if indent >= 4 and not stack and source.lower().endswith(".md"):
            i += 1
            continue
        if heading := HEADING.match(line):
            stack.clear()
            level = len(heading[1])
            title = re.sub(r"\s+#+$", "", heading[2])
            while headings and headings[-1][0] >= level:
                headings.pop()
            headings.append((level, title, i + 1))
            if task_heading(line):
                add(i, i + 1, "heading", title)
            i += 1
            continue
        if table_at(i):
            header = i
            names = cells(line)
            valid = (len(names) == len(cells(lines[i + 1])) and all(names) and len(set(names)) == len(names))
            if not valid:
                error(i, "missing, duplicate or mismatched table column names")
            i += 2
            while i < len(lines) and "|" in lines[i] and not HEADING.match(lines[i]):
                values = cells(lines[i])
                if len(values) != len(names):
                    error(i, f"table row has {len(values)} cells, expected {len(names)}")
                elif valid and any(values):
                    columns = dict(zip(names, values))
                    content = " / ".join(f"{name}: {value}" for name, value in columns.items())
                    add(i, i + 1, "table", content, columns, header + 1)
                i += 1
            if i == header + 2:
                error(header, "table has no rows")
            continue
        if line.strip().startswith("|") and line.strip().endswith("|"):
            error(i, "unrecognized table syntax or missing header separator")
            i += 1
            continue
        item = ITEM.match(line)
        kind = "paragraph" if not item else ("step" if item[2][0].isdigit() else "list")
        parts = [item[3] if item else line.strip()]
        start = i
        i += 1
        while i < len(lines) and lines[i] and not (HEADING.match(lines[i]) or ITEM.match(lines[i]) or table_at(i)):
            if lines[i].strip().startswith("|"):
                break
            parts.append(lines[i].strip())
            i += 1
        content = "\n".join(parts).strip()
        if not content:
            error(start, "empty list item")
        else:
            add(start, i, kind, content)
            if item:
                stack.append((indent, {"line": start + 1, "content": content}))
    return rows
