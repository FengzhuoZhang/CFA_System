"""Convert the five proofread LaTeX note files into page-addressable HTML.

Run from any directory with `python3 website/build_notes.py`. Pandoc is needed
only when rebuilding content, not when serving the website. Formulas are emitted
as native MathML so the reader works without a remote JavaScript dependency.
"""

from __future__ import annotations

from html import unescape
from pathlib import Path
import json
import re
import subprocess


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


def plain_html(fragment: str) -> str:
    return " ".join(unescape(HTML_TAG.sub("", fragment)).split())


def normalize_for_html(source: str) -> str:
    """Undo print-only sizing macros which Pandoc otherwise silently drops."""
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
    return result.stdout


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


def build_one(note_id: str, title: str, filename: str, expected_pages: int) -> dict:
    tex = (SOURCES / filename).read_text(encoding="utf-8")
    html = rewrite_images(convert(tex))
    source_images = len(re.findall(r"\\includegraphics(?:\[[^]]*\])?\{[^}]+\}", tex))
    rendered_images = len(IMAGE.findall(html))
    if rendered_images != source_images:
        raise ValueError(f"{filename}: {source_images} source images, {rendered_images} HTML images")

    source_tables = len(re.findall(r"\\begin\{(?:longtable|tabular)\}", tex))
    html_tables = len(re.findall(r"<table\b", html))
    if html_tables != source_tables:
        raise ValueError(f"{filename}: {source_tables} source tables, {html_tables} HTML tables")

    sections = []
    section = None
    for number, body in page_chunks(html, expected_pages):
        chapter = chapter_on_page(body)
        if section is None or (chapter and chapter != section["title"]):
            section = {
                "id": f"{note_id}-section-{len(sections) + 1}",
                "title": chapter or "Opening pages",
                "pages": [],
            }
            sections.append(section)
        section["pages"].append({
            "number": number,
            "title": page_title(body, number, chapter),
            "html": body,
        })

    print(f"{title}: {expected_pages} pages, {len(sections)} sections, "
          f"{source_tables} tables, {source_images} pictures")
    return {"id": note_id, "title": title, "sections": sections}


def main() -> None:
    notes = [build_one(*spec) for spec in NOTES]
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
