r"""Restore the source PDFs' bullet hierarchy in the HTML note reader.

Most bullets in the PDF notes are vector circles. Their text was extracted as
indented LaTeX paragraphs rather than ``\item`` commands. The saved geometry
map identifies the first native line of each bullet; this module keeps the
paragraphs editable while rebuilding nested HTML lists around those lines.
"""

from __future__ import annotations

from html import unescape
from pathlib import Path
import json
import re


BULLETS = Path(__file__).resolve().parent / "data" / "note_bullets.json"
PAGE = re.compile(r"\\(?:subsection|section)\*\{(?:Source|Original) page (\d+)\}")
NATIVE = re.compile(
    r"^(?P<prefix>\\noindent[ \t]*(?:\\hspace\*\{(?P<indent>[0-9.]+)"
    r"(?P<unit>em|mm)\})?)(?P<content>.*)\\par$"
)
MARKER = re.compile(r'<span id="note-line-(\d+)-(\d+)"></span>')
TAG = re.compile(r"<!--.*?-->|<![^>]*>|</?[A-Za-z][^>]*>", re.DOTALL)
VOID = frozenset({"area", "base", "br", "col", "embed", "hr", "img", "input",
                  "link", "meta", "param", "source", "track", "wbr"})


def load_bullets() -> dict:
    if not BULLETS.is_file():
        raise FileNotFoundError(f"Missing {BULLETS}; regenerate the note bullet map")
    return json.loads(BULLETS.read_text(encoding="utf-8"))


def annotate_native_lines(tex: str, note_id: str) -> tuple[str, dict[int, dict[int, tuple[float, str]]]]:
    """Add invisible Pandoc-compatible anchors to native PDF text lines."""
    compact = note_id in {"core-1", "core-2", "core-3"}
    page = None
    first_group_seen = False
    in_native_group = False
    ordinal = 0
    metadata: dict[int, dict[int, tuple[float, str]]] = {}
    output = []
    for line in tex.splitlines(keepends=True):
        page_match = PAGE.search(line)
        if page_match:
            page = int(page_match.group(1))
            first_group_seen = False
            in_native_group = False
            ordinal = 0
            metadata[page] = {}
            output.append(line)
            continue
        if compact and page is not None and not first_group_seen and r"\begingroup\small" in line:
            first_group_seen = True
            in_native_group = True
        if compact and in_native_group and r"\endgroup" in line:
            in_native_group = False
        body = line.rstrip("\r\n")
        match = NATIVE.match(body) if page is not None else None
        native = match and (in_native_group if compact else match.group("unit") is not None)
        if not native:
            output.append(line)
            continue
        indent = float(match.group("indent") or 0)
        unit = match.group("unit") or ("em" if compact else "mm")
        metadata[page][ordinal] = (indent, unit)
        anchor = f"note-line-{page}-{ordinal}"
        line_end = line[len(body):]
        output.append(match.group("prefix") + rf"\hypertarget{{{anchor}}}{{}}"
                      + match.group("content") + r"\par" + line_end)
        ordinal += 1
    return "".join(output), metadata


def split_blocks(fragment: str) -> list[str]:
    """Split Pandoc's HTML fragment at top-level tags without rewriting content."""
    blocks = []
    depth = 0
    start = 0
    cursor = 0
    for token in TAG.finditer(fragment):
        raw = token.group(0)
        if raw.startswith("<!"):
            continue
        closing = raw.startswith("</")
        name = re.match(r"</?([A-Za-z][\w:-]*)", raw)
        if name is None:
            continue
        void = name.group(1).lower() in VOID or raw.endswith("/>")
        if not closing and depth == 0:
            if fragment[cursor:token.start()].strip():
                blocks.append(fragment[cursor:token.start()])
            start = token.start()
        if closing:
            depth -= 1
            if depth < 0:
                raise ValueError("Unexpected closing HTML tag in note page")
            if depth == 0:
                blocks.append(fragment[start:token.end()])
                cursor = token.end()
        elif void:
            if depth == 0:
                blocks.append(fragment[token.start():token.end()])
                cursor = token.end()
        else:
            depth += 1
    if depth:
        raise ValueError("Unclosed HTML tag in note page")
    if fragment[cursor:].strip():
        blocks.append(fragment[cursor:])
    return blocks


def topic_title(block: str) -> str:
    clean = re.sub(r"<annotation\b[^>]*>.*?</annotation>", "", block, flags=re.DOTALL)
    clean = unescape(re.sub(r"<[^>]+>", "", clean))
    clean = " ".join(clean.split()).strip("•· ")
    return clean[:110].rstrip() + ("…" if len(clean) > 110 else "")


def join_topic_lines(first: str, continuation: str) -> str:
    """Join a wrapped heading without inserting a space between Han glyphs."""
    han = re.compile(r"[\u3400-\u9fff]")
    separator = "" if han.fullmatch(first[-1:]) and han.fullmatch(continuation[:1]) else " "
    return first + separator + continuation


def structure_page(
    html: str, page: int, native: dict[int, tuple[float, str]], bullets: list[dict],
    *, stack: list[tuple[int, float, str]] | None = None, close_at_end: bool = True,
) -> tuple[str, list[dict]]:
    """Nest source bullets; optionally keep lists open into the next page."""
    bullet_by_line = {}
    for bullet in bullets:
        if bullet.get("kind", "line") != "line":
            continue
        index = int(bullet["line_index"])
        if index not in native:
            raise ValueError(f"Source page {page}: bullet line {index} missing in LaTeX")
        if index in bullet_by_line:
            raise ValueError(f"Source page {page}: duplicate bullet on line {index}")
        bullet_by_line[index] = bullet

    result = []
    if stack is None:
        stack = []
    topics = []
    seen = set()
    pending_topic = None

    def close_lists() -> None:
        while stack:
            result.append("</li></ul>")
            stack.pop()

    def open_list(level: int, indent: float, unit: str) -> None:
        # A page may start partway through a list. Keep its absolute source
        # level visible even though HTML lists cannot span separate pages.
        offset = min(max(level - 1, 0) * .85, 5.1) if not stack else 0
        style = f' style="margin-left: {offset:g}em"' if offset else ""
        result.append(f'<ul class="note-source-list" data-depth="{level}"{style}><li>')
        stack.append((level, indent, unit))

    for block in split_blocks(html):
        if re.match(r"<h[1-3]\b", block) and re.search(r"第[一二三四五六七八九十百0-9]+章", topic_title(block)):
            close_lists()
        marker = MARKER.search(block)
        if marker is None:
            pending_topic = None
            result.append(block)
            continue
        marker_page, index = map(int, marker.groups())
        if marker_page != page or index not in native:
            raise ValueError(f"Unexpected native line marker {marker.group(0)}")
        seen.add(index)
        indent, unit = native[index]
        bullet = bullet_by_line.get(index)
        if bullet is not None:
            pending_topic = None
            level = int(bullet["depth"])
            if level < 0:
                raise ValueError(f"Source page {page}: negative bullet depth")
            if stack and level <= stack[-1][0]:
                while stack and level < stack[-1][0]:
                    result.append("</li></ul>")
                    stack.pop()
                if stack and level == stack[-1][0]:
                    result.append("</li><li>")
                    stack[-1] = (level, indent, unit)
                else:
                    open_list(level, indent, unit)
            else:
                open_list(level, indent, unit)
            if level == 1:
                title = topic_title(block)
                if title:
                    topics.append({"title": title, "page": page,
                                   "anchor": f"note-line-{page}-{index}"})
                    pending_topic = (index, indent, unit, topics[-1])
        elif pending_topic:
            previous_index, topic_indent, topic_unit, topic = pending_topic
            continuation = topic_title(block)
            if (index == previous_index + 1 and unit == topic_unit
                    and abs(indent - topic_indent) < 0.01
                    and 0 < len(continuation) <= 12
                    and len(topic["title"]) + len(continuation) <= 110):
                topic["title"] = join_topic_lines(topic["title"], continuation)
                pending_topic = None
            else:
                pending_topic = None
        if bullet is None and stack:
            parent_indent, parent_unit = stack[-1][1:]
            if unit == parent_unit and indent > parent_indent + 0.01:
                relative = min(indent - parent_indent, 8)
                block = re.sub(r"^<p\b", f'<p style="margin-left: {relative:g}{unit}"',
                               block, count=1)
        elif bullet is None and indent > 0:
            block = re.sub(r"^<p\b", f'<p style="margin-left: {min(indent, 8):g}{unit}"',
                           block, count=1)
        result.append(block)
    if close_at_end:
        close_lists()
    missing = set(bullet_by_line) - seen
    if missing:
        raise ValueError(f"Source page {page}: {len(missing)} bullet anchors missing in HTML")
    return "\n".join(result), topics
