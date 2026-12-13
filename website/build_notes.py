"""Convert the five proofread LaTeX note files into continuous HTML notes.

Run from any directory with `python3 website/build_notes.py`. Pandoc is needed
only when rebuilding content, not when serving the website. Each note also
retains source-page anchors for older links. Formulas are emitted as native
MathML so the reader works without a remote JavaScript dependency.
"""

from __future__ import annotations

from html import unescape
from pathlib import Path
import json
import re
import subprocess

if __package__:
    from .note_hierarchy import annotate_native_lines, load_bullets, structure_page
else:
    from note_hierarchy import annotate_native_lines, load_bullets, structure_page


ROOT = Path(__file__).resolve().parents[1]
SOURCES = ROOT / "extracted_files"
OUTPUT = ROOT / "website" / "data" / "notes.json"

NOTES = (
    ("core-1", "Core 1 · Asset Allocation", "Core 1 Asset Allocation 笔记.tex", 48),
    ("core-2", "Core 2 · Portfolio Construction", "Core 2 Portfolio Construction 笔记.tex", 111),
    ("core-3", "Core 3 · Performance Measurement", "Core 3 Performance Measurement 笔记.tex", 50),
    ("core-4", "Core 4 · Derivatives and Risk Management", "Core 4 Derivatives and Risk Management 笔记.tex", 61),
    ("pathway", "Pathway · Portfolio Management", "Pathway-Portfolio Management 笔记.tex", 172),
)

PAGE_HEADING = re.compile(
    r'<h[12]\b[^>]*\bid="(?:source|original)-page-(\d+)"[^>]*>.*?</h[12]>\s*',
    re.IGNORECASE | re.DOTALL,
)
HTML_TAG = re.compile(r"<[^>]+>")
CHAPTER = re.compile(r"^第[一二三四五六七八九十百0-9]+章\s*.+")
PARAGRAPH = re.compile(r"<(?:p|h[2-5])\b[^>]*>(.*?)</(?:p|h[2-5])>", re.DOTALL | re.IGNORECASE)
IMAGE = re.compile(r'<img\b[^>]*\bsrc="([^"]+)"[^>]*>', re.IGNORECASE)
INLINE_COLOR = re.compile(r'(?P<property>background-color|color):\s*(?P<value>[A-Za-z][A-Za-z0-9!]*)(?=[;"\s])')
CELL_COLOR = re.compile(r'\\cellcolor\{(?P<color>[A-Za-z][A-Za-z0-9!]*)\}')
COLORED_TABLE_CELL = re.compile(
    r'<(?P<tag>td|th)(?P<attrs>[^>]*)>\s*'
    r'<span style="background-color: (?P<color>#[0-9a-f]{6})">'
    r'(?P<body>.*?)</span>\s*</(?P=tag)>',
    re.DOTALL | re.IGNORECASE,
)
MATH_REGION = re.compile(
    r'\\begin\{(?P<env>align\*?|equation\*?|gather\*?)\}.*?'
    r'\\end\{(?P=env)\}|'
    r'\\\[.*?\\\]|\\\(.*?\\\)|(?<!\\)\$(?:\\.|[^$])*\$',
    re.DOTALL,
)

SOURCE_COLORS = {
    "red": (220, 45, 30),
    "orange": (255, 175, 56),
    "blue": (61, 168, 245),
    "green": (117, 201, 64),
    "yellow": (255, 255, 0),
    "white": (255, 255, 255),
    "black": (0, 0, 0),
}


def plain_html(fragment: str) -> str:
    return " ".join(unescape(HTML_TAG.sub("", fragment)).split())


def normalize_for_html(source: str) -> str:
    """Undo print-only sizing macros which Pandoc otherwise silently drops."""
    source = preserve_fcolorbox_content(source)
    source = inline_table_cell_colors(source)
    source = strip_unsupported_math_colors(source)
    source = normalize_math_bold_text(source)
    table_box = re.compile(
        r"\\resizebox\{\\linewidth\}\{!\}\{(\\begin\{tabular\}.*?\\end\{tabular\})\}",
        re.DOTALL,
    )
    math_box = re.compile(r"\\resizebox\{\\linewidth\}\{!\}\{(\$.*?\$)\}", re.DOTALL)
    source = table_box.sub(lambda match: match.group(1), source)
    source = math_box.sub(lambda match: match.group(1)[1:-1], source)
    if r"\resizebox" in source:
        raise ValueError("Unconverted resizebox; content would disappear in HTML")

    # The TeX sources use old \rm in some subscripts. Pandoc 2.10 cannot parse
    # these into MathML, although XeLaTeX accepts them. Replace only for HTML.
    old_rm = re.compile(
        r"\\rm[ \t]+([A-Za-z0-9]+(?:[,/][A-Za-z0-9]+)*(?:\\[ \t]+[A-Za-z]+)*)"
    )
    source = old_rm.sub(
        lambda match: r"\text{" + match.group(1).replace(r"\ ", " ") + "}",
        source,
    )
    if re.search(r"\\rm\b", source):
        raise ValueError("Unconverted old-style math roman command")
    return source


def preserve_fcolorbox_content(source: str) -> str:
    """Pandoc drops framed color boxes, including their text and formulas."""
    command = r"\fcolorbox"

    def argument(start: int) -> tuple[str, int]:
        if start >= len(source) or source[start] != "{":
            raise ValueError("Expected a braced fcolorbox argument")
        depth = 1
        index = start + 1
        while index < len(source):
            if source[index:index + 2] in (r"\{", r"\}"):
                index += 2
                continue
            if source[index] == "{":
                depth += 1
            elif source[index] == "}":
                depth -= 1
                if depth == 0:
                    return source[start + 1:index], index + 1
            index += 1
        raise ValueError("Unclosed fcolorbox argument")

    result = []
    position = 0
    while True:
        start = source.find(command + "{", position)
        if start < 0:
            result.append(source[position:])
            break
        result.append(source[position:start])
        index = start + len(command)
        border, index = argument(index)
        background, index = argument(index)
        content, index = argument(index)
        colored = r"\textcolor{" + border + "}{" + content + "}"
        if background.lower() != "white":
            colored = r"\colorbox{" + background + "}{" + colored + "}"
        result.append(colored)
        position = index
    return "".join(result)


def convert(source: str) -> str:
    result = subprocess.run(
        ["pandoc", "-f", "latex", "-t", "html5", "--mathml"],
        input=normalize_for_html(source),
        text=True,
        capture_output=True,
        check=True,
    )
    if result.stderr.strip():
        raise RuntimeError("Pandoc warnings indicate math or content loss:\n" + result.stderr)
    return color_table_cells(normalize_inline_colors(result.stdout))


def inline_table_cell_colors(source: str) -> str:
    """Turn LaTeX cell fills into spans Pandoc can carry into HTML."""
    result = []
    position = 0
    for match in CELL_COLOR.finditer(source):
        if match.start() < position:
            continue
        result.append(source[position:match.start()])
        index = match.end()
        depth = 0
        while index < len(source):
            if depth == 0 and (source[index] == '&' or
                               source.startswith(r'\\', index) or
                               source.startswith(r'\tabularnewline', index)):
                break
            if source[index:index + 2] in (r'\&', r'\{', r'\}'):
                index += 2
                continue
            if source[index] == '{':
                depth += 1
            elif source[index] == '}':
                depth -= 1
            index += 1
        result.append(r'\colorbox{' + match.group('color') + '}{' +
                      source[match.end():index].strip() + '}')
        position = index
    result.append(source[position:])
    return ''.join(result)


def strip_unsupported_math_colors(source: str) -> str:
    """Keep colored formula content when Pandoc renders MathML."""
    commands = {'textcolor': 2, 'colorbox': 2, 'fcolorbox': 3}

    def braced(text: str, start: int) -> tuple[str, int]:
        if start >= len(text) or text[start] != '{':
            raise ValueError('Expected a braced LaTeX color argument')
        depth = 1
        index = start + 1
        while index < len(text):
            if text[index:index + 2] in (r'\{', r'\}'):
                index += 2
                continue
            if text[index] == '{':
                depth += 1
            elif text[index] == '}':
                depth -= 1
                if depth == 0:
                    return text[start + 1:index], index + 1
            index += 1
        raise ValueError('Unclosed LaTeX color argument')

    def uncolor(text: str) -> str:
        result = []
        index = 0
        while index < len(text):
            name = next((name for name in commands
                         if text.startswith('\\' + name + '{', index)), None)
            if name is None:
                result.append(text[index])
                index += 1
                continue
            cursor = index + len(name) + 1
            args = []
            for _ in range(commands[name]):
                value, cursor = braced(text, cursor)
                args.append(value)
            result.append(uncolor(args[-1]))
            index = cursor
        return ''.join(result)

    return MATH_REGION.sub(lambda match: uncolor(match.group(0)), source)


def normalize_math_bold_text(source: str) -> str:
    """Pandoc accepts math textbf, but not textbf nested inside math text."""
    nested = re.compile(r"\\text\{\\textbf\{([^{}]*)\}\}")

    def replace(match: re.Match[str]) -> str:
        region = nested.sub(lambda part: r"\textbf{" + part.group(1) + "}",
                            match.group(0))
        if r"\text{\textbf{" in region:
            raise ValueError("Unconverted nested bold math text")
        return region

    return MATH_REGION.sub(replace, source)


def color_table_cells(html: str) -> str:
    """Expand an all-cell color span to the HTML table cell background."""
    def replace(match: re.Match[str]) -> str:
        tag, attrs = match.group('tag'), match.group('attrs')
        color = match.group('color')
        if 'style="' in attrs:
            attrs = attrs.replace('style="', f'style="background-color: {color}; ', 1)
        else:
            attrs += f' style="background-color: {color}"'
        return f'<{tag}{attrs}>' + match.group('body') + f'</{tag}>'

    return COLORED_TABLE_CELL.sub(replace, html)


def normalize_inline_colors(html: str) -> str:
    """Convert Pandoc's xcolor names/mixes into valid source-like CSS colors."""
    def replace(match: re.Match[str]) -> str:
        value = match.group("value")
        parts = value.split("!")
        color = SOURCE_COLORS.get(parts[0].lower())
        if color is None:
            return match.group(0)
        index = 1
        while index < len(parts):
            try:
                weight = int(parts[index]) / 100
            except ValueError:
                return match.group(0)
            other_name = parts[index + 1].lower() if index + 1 < len(parts) else "white"
            other = SOURCE_COLORS.get(other_name)
            if other is None:
                return match.group(0)
            color = tuple(round(weight * first + (1 - weight) * second)
                          for first, second in zip(color, other))
            index += 2
        # The source PDF's yellow fill is RGB (1, 1, 0.4902).
        if value.lower() == "yellow!50":
            color = (255, 255, 125)
        return f'{match.group("property")}: #{color[0]:02x}{color[1]:02x}{color[2]:02x}'

    return INLINE_COLOR.sub(replace, html)


def page_chunks(html: str, expected_pages: int) -> list[tuple[int, str]]:
    headings = list(PAGE_HEADING.finditer(html))
    numbers = [int(match.group(1)) for match in headings]
    if numbers != list(range(1, expected_pages + 1)):
        raise ValueError(f"Missing/reordered PDF page markers: {numbers}")
    chunks = []
    intro = html[: headings[0].start()]
    for index, heading in enumerate(headings):
        end = headings[index + 1].start() if index + 1 < len(headings) else len(html)
        body = html[heading.end() : end].strip()
        if index == 0:
            body = intro + body
        chunks.append((numbers[index], body))
    return chunks


def chapter_on_page(body: str) -> str | None:
    for paragraph in PARAGRAPH.findall(body):
        text = plain_html(paragraph)
        if CHAPTER.match(text):
            return text[:140]
    return None


def page_title(body: str, number: int, chapter: str | None) -> str:
    if chapter:
        return chapter
    for paragraph in PARAGRAPH.findall(body):
        text = plain_html(paragraph)
        if text and not text.startswith(("Transcribed from", "Embedded material from")):
            return text[:84] + ("…" if len(text) > 84 else "")
    return f"Page {number}"


def rewrite_images(html: str) -> str:
    def replace(match: re.Match[str]) -> str:
        src = unescape(match.group(1))
        filename = Path(src).name
        if not (SOURCES / "pictures" / filename).is_file():
            raise ValueError(f"Missing note picture {filename}")
        return match.group(0).replace(f'src="{match.group(1)}"', f'src="/pictures/{filename}"')

    return IMAGE.sub(replace, html)


def build_one(note_id: str, title: str, filename: str, expected_pages: int,
              bullet_pages: dict) -> dict:
    tex = (SOURCES / filename).read_text(encoding="utf-8")
    annotated, native_lines = annotate_native_lines(tex, note_id)
    html = rewrite_images(convert(annotated))
    source_images = len(re.findall(r"\\includegraphics(?:\[[^]]*\])?\{[^}]+\}", tex))
    rendered_images = len(IMAGE.findall(html))
    if rendered_images != source_images:
        raise ValueError(f"{filename}: {source_images} source images, {rendered_images} HTML images")

    source_tables = len(re.findall(r"\\begin\{(?:longtable|tabular)\}", tex))
    html_tables = len(re.findall(r"<table\b", html))
    if html_tables != source_tables:
        raise ValueError(f"{filename}: {source_tables} source tables, {html_tables} HTML tables")

    page_bodies = list(page_chunks(html, expected_pages))
    sections = []
    section = None
    outline = []
    current_topic = None
    for number, body in page_bodies:
        chapter = chapter_on_page(body)
        if section is None or (chapter and chapter != section["title"]):
            section = {
                "id": f"{note_id}-section-{len(sections) + 1}",
                "title": chapter or "Opening pages",
                "pages": [],
            }
            sections.append(section)
            current_topic = None
        structured, topics = structure_page(
            body, number, native_lines.get(number, {}),
            bullet_pages.get(str(number), []),
        )
        if plain_html(structured) != plain_html(body):
            raise ValueError(f"{filename} page {number}: list reconstruction changed text")
        if structured.count("<ul") != structured.count("</ul>") or \
           structured.count("<li") != structured.count("</li>"):
            raise ValueError(f"{filename} page {number}: unbalanced reconstructed list")
        outline.extend(topics)
        title_for_page = (topics[0]["title"] if topics else
                          chapter or current_topic or page_title(body, number, chapter))
        section["pages"].append({
            "number": number,
            "title": title_for_page,
            "html": structured,
        })
        if topics:
            current_topic = topics[-1]["title"]

    if not outline:
        raise ValueError(f"{filename}: no first-level topics found in PDF bullet map")

    # A source PDF page can end inside a nested bullet item. Build a second,
    # continuous reading fragment with the same list stack across page breaks.
    # Keep the individually balanced page fragments above for compatibility.
    continuous_stack = []
    full_parts = []
    full_outline = []
    for number, body in page_bodies:
        full_parts.append(f'<span id="source-page-{number}" class="source-page-anchor"></span>')
        part, topics = structure_page(
            body, number, native_lines.get(number, {}),
            bullet_pages.get(str(number), []), stack=continuous_stack,
            close_at_end=number == expected_pages,
        )
        full_parts.append(part)
        full_outline.extend(topics)
    full_html = "\n".join(full_parts)
    if full_outline != outline:
        raise ValueError(f"{filename}: continuous topic outline differs from page outline")
    if plain_html(full_html) != plain_html("\n".join(body for _, body in page_bodies)):
        raise ValueError(f"{filename}: continuous list reconstruction changed text")
    if full_html.count("<ul") != full_html.count("</ul>") or \
       full_html.count("<li") != full_html.count("</li>"):
        raise ValueError(f"{filename}: unbalanced continuous lists")
    if continuous_stack:
        raise ValueError(f"{filename}: continuous list stack was not closed")

    print(f"{title}: {expected_pages} pages, {len(sections)} sections, "
          f"{len(outline)} topics, {source_tables} tables, {source_images} pictures")
    return {"id": note_id, "title": title, "sections": sections,
            "outline": outline, "full_html": full_html}


def main() -> None:
    bullets = load_bullets()
    notes = [build_one(*spec, bullets.get(spec[0], {})) for spec in NOTES]
    pictures = {
        Path(src).name
        for note in notes
        for section in note["sections"]
        for page in section["pages"]
        for src in IMAGE.findall(page["html"])
    }
    source_pictures = {path.name for path in (SOURCES / "pictures").iterdir() if path.is_file()}
    if pictures != source_pictures:
        raise ValueError(f"Picture mismatch: {len(pictures)} used, {len(source_pictures)} available; "
                         f"missing={source_pictures - pictures}; extra={pictures - source_pictures}")
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(notes, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"Wrote {OUTPUT.relative_to(ROOT)}: "
          f"{sum(len(section['pages']) for note in notes for section in note['sections'])} pages, "
          f"{len(pictures)} pictures")


if __name__ == "__main__":
    main()
