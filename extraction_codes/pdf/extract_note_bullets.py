"""Recover the notes' PDF bullet hierarchy and map it to editable TeX lines.

Most bullets in the five source PDFs are vector circles, not text glyphs. The
original PDF-to-LaTeX pass preserved their text indentation but did not emit
``\\item`` for these native lines. This script records the actual bullet starts
and depths so the website can restore their list hierarchy without guessing
which wrapped lines begin new items.

Run with the extraction environment Python (pdfplumber is required):

    python extraction_codes/pdf/extract_note_bullets.py

The output uses zero-based ``line_index`` within each page's native TeX lines.
Core 4 and Pathway chapter headings are ``\\subsection*`` entries rather than
``\\noindent`` lines; they are recorded as ``kind: chapter, line_index: -1``.
An unmatched vector circle is reported, never assigned an arbitrary line.
"""

from __future__ import annotations

from collections import Counter
from difflib import SequenceMatcher
import json
import logging
from pathlib import Path
import re
import sys
import unicodedata

import pdfplumber


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "extraction_codes" / "qa"))
from check_note_style_text import strip_style  # noqa: E402

SOURCES = ROOT / "original_files"
EXTRACTED = ROOT / "extracted_files"
OUTPUT = ROOT / "website" / "data" / "note_bullets.json"
REPORT = ROOT / "extraction_codes" / "qa" / "note_bullets_report.json"

NOTES = (
    ("core-1", "Core 1 Asset Allocation 笔记", 48, "source"),
    ("core-2", "Core 2 Portfolio Construction 笔记", 111, "source"),
    ("core-3", "Core 3 Performance Measurement 笔记", 50, "source"),
    ("core-4", "Core 4 Derivatives and Risk Management 笔记", 61, "original"),
    ("pathway", "Pathway-Portfolio Management 笔记", 172, "original"),
)

# The source PDFs use 4.5 pt filled circle paths at a 21 pt horizontal grid.
# Curves elsewhere on the page are ignored, including circles in diagrams.
BULLET_X0 = 39.8
BULLET_STEP = 21.0
BULLET_SIZE = 4.5
MAX_DEPTH = 8
MATCH_THRESHOLD = 0.53
MAX_VERTICAL_DISTANCE = 9.0
EXACT_TEXT_VERTICAL_DISTANCE = 15.0

RADICALS = str.maketrans({
    "⻛": "风", "⻓": "长", "⻉": "贝", "⻆": "角", "⻅": "见",
    "⺠": "民", "⻢": "马", "⻔": "门", "⼀": "一", "⽣": "生",
})

logging.getLogger("pdfminer").setLevel(logging.ERROR)


def is_bullet(curve: dict) -> tuple[bool, int]:
    if abs(curve["width"] - BULLET_SIZE) > .15 or abs(curve["height"] - BULLET_SIZE) > .15:
        return False, -1
    depth = round((curve["x0"] - BULLET_X0) / BULLET_STEP)
    return (0 <= depth <= MAX_DEPTH
            and abs(curve["x0"] - (BULLET_X0 + BULLET_STEP * depth)) <= .65), depth


def tex_pages(tex: str, kind: str, count: int) -> dict[int, str]:
    marker = "Source" if kind == "source" else "Original"
    chunks = re.split(rf"\\(?:sub)?section\*\{{{marker} page (\d+)\}}\n", tex)
    result = {int(chunks[i]): chunks[i + 1]
              for i in range(1, len(chunks) - 1, 2)}
    if set(result) != set(range(1, count + 1)):
        raise ValueError(f"Missing or duplicate {marker} page markers")
    return result


def native_lines(page_tex: str, kind: str) -> list[str]:
    if kind == "source":
        group = re.search(r"\\begingroup\\small\n(.*?)\\endgroup", page_tex, re.S)
        if not group:
            raise ValueError("Missing native text group")
        return [line for line in group.group(1).splitlines()
                if line.startswith(r"\noindent ") and line.endswith(r"\par")]
    return [line for line in page_tex.splitlines()
            if line.startswith(r"\noindent\hspace*{") and line.endswith(r"\par")]


def plain_tex(line: str) -> str:
    """Remove presentation macros while keeping their text arguments."""
    line = strip_style(line)
    line = re.sub(r"^\\noindent\s*\\hspace\*\{[^}]+\}", "", line)
    line = re.sub(r"^\\noindent\s*", "", line)
    line = re.sub(r"\\par$", "", line)
    line = line.replace(r"\textbackslash{}", "\\")
    line = line.replace(r"\%", "%").replace(r"\&", "&")
    line = line.replace(r"\$", "$").replace(r"\#", "#")
    line = line.replace(r"\_", "_").replace(r"\{", "{").replace(r"\}", "}")
    line = re.sub(r"\\[A-Za-z@]+\*?(?:\[[^]]*\])?", "", line)
    line = line.replace("{", "").replace("}", "")
    return " ".join(line.split())


def key(value: str) -> str:
    normalized = unicodedata.normalize("NFKC", value.translate(RADICALS))
    return "".join(char.lower() for char in normalized if char.isalnum())


def nearest_pdf_line(bullet: dict, lines: list[dict]) -> tuple[str, float]:
    center = (bullet["top"] + bullet["bottom"]) / 2
    # y_tolerance=8 merges English and Chinese runs on the same visual line.
    line = min(lines, key=lambda item: abs((item["top"] + item["bottom"]) / 2 - center))
    distance = abs((line["top"] + line["bottom"]) / 2 - center)
    return line["text"], distance


def acceptable_match(score: float, distance: float) -> bool:
    # Table line boxes may center a little below their bullet. Require a much
    # stronger text match before accepting those farther pairings.
    return (distance <= MAX_VERTICAL_DISTANCE or
            (score >= .7 and distance <= EXACT_TEXT_VERTICAL_DISTANCE))


def chapter_text(page_tex: str) -> str | None:
    match = re.search(r"\\subsection\*\{([^\n]+)\}", page_tex)
    return plain_tex(match.group(1)) if match else None


def extract_note(note_id: str, stem: str, count: int, kind: str) -> tuple[dict, dict]:
    pages = tex_pages((EXTRACTED / f"{stem}.tex").read_text(encoding="utf-8"), kind, count)
    metadata: dict[str, list[dict]] = {}
    unmatched: list[dict] = []
    depth_counts: Counter[int] = Counter()
    source_bullets = 0
    with pdfplumber.open(SOURCES / f"{stem}.pdf") as pdf:
        if len(pdf.pages) != count:
            raise ValueError(f"{stem}: expected {count} PDF pages, found {len(pdf.pages)}")
        for page_number, page in enumerate(pdf.pages, 1):
            page_tex = pages[page_number]
            native = native_lines(page_tex, kind)
            native_text = [plain_tex(line) for line in native]
            native_keys = [key(line) for line in native_text]
            bullets = []
            for curve in page.curves:
                valid, depth = is_bullet(curve)
                if valid:
                    bullets.append((curve, depth))
            bullets.sort(key=lambda item: (item[0]["top"], item[0]["x0"]))
            source_bullets += len(bullets)
            if not bullets:
                continue
            pdf_lines = page.extract_text_lines(y_tolerance=8)
            entries = []
            last_index = -1
            for curve, depth in bullets:
                pdf_text, vertical_distance = nearest_pdf_line(curve, pdf_lines)
                if depth == 0 and kind == "original":
                    chapter = chapter_text(page_tex)
                    score = SequenceMatcher(None, key(pdf_text), key(chapter or "")).ratio()
                    if chapter and score >= MATCH_THRESHOLD and acceptable_match(score, vertical_distance):
                        entries.append({"line_index": -1, "depth": 0, "kind": "chapter", "text": chapter})
                        depth_counts[0] += 1
                        continue
                source_key = key(pdf_text)
                candidates = ((SequenceMatcher(None, source_key, target).ratio(), index)
                              for index, target in enumerate(native_keys)
                              if index > last_index and source_key and target)
                best_score, best_index = max(candidates, key=lambda result: (result[0], -result[1]),
                                             default=(0.0, -1))
                if (best_index >= 0 and best_score >= MATCH_THRESHOLD
                        and acceptable_match(best_score, vertical_distance)):
                    entries.append({"line_index": best_index, "depth": depth,
                                    "kind": "line", "text": native_text[best_index]})
                    depth_counts[depth] += 1
                    last_index = best_index
                else:
                    unmatched.append({
                        "page": page_number, "depth": depth,
                        "pdf_text": pdf_text[:160], "pdf_y": round(curve["top"], 2),
                        "vertical_distance": round(vertical_distance, 2),
                        "best_tex_line_index": best_index,
                        "best_text_score": round(best_score, 3),
                        "best_tex_text": native_text[best_index][:160] if best_index >= 0 else "",
                    })
            if entries:
                metadata[str(page_number)] = entries
    report = {
        "source_pages": count,
        "source_bullets": source_bullets,
        "matched_bullets": sum(depth_counts.values()),
        "unmatched_bullets": len(unmatched),
        "matched_by_depth": {str(depth): count for depth, count in sorted(depth_counts.items())},
        "unmatched": unmatched,
    }
    return metadata, report


def add_verified_core2_table_bullet(metadata: dict, report: dict) -> None:
    """Attach the page-70 table bullet verified against the rendered PDF."""
    note = report["core-2"]
    if len(note["unmatched"]) != 1:
        raise ValueError("Core 2 table-bullet review needs updating")
    candidate = note["unmatched"][0]
    if not (candidate["page"] == 70 and candidate["depth"] == 2
            and candidate["best_tex_line_index"] == 13
            and key(candidate["pdf_text"]) == key("核心特")):
        raise ValueError("Core 2 page-70 bullet no longer matches reviewed source")
    stem = "Core 2 Portfolio Construction 笔记"
    page_tex = tex_pages((EXTRACTED / f"{stem}.tex").read_text(encoding="utf-8"),
                         "source", 111)[70]
    line = plain_tex(native_lines(page_tex, "source")[13])
    if not line.startswith("模型 核心特 征"):
        raise ValueError("Core 2 page-70 table header changed")
    entries = metadata["core-2"]["70"]
    if any(item["line_index"] == 13 for item in entries):
        raise ValueError("Core 2 table bullet already assigned")
    entries.append({"line_index": 13, "depth": 2, "kind": "line", "text": line})
    entries.sort(key=lambda item: item["line_index"])
    note["matched_bullets"] += 1
    note["unmatched_bullets"] = 0
    note["matched_by_depth"]["2"] += 1
    note["manual_matches"] = [{"page": 70, "depth": 2, "line_index": 13,
                               "reason": "Rendered PDF shows the vector bullet beside the second table header."}]
    note["unmatched"] = []


def main() -> None:
    metadata = {}
    report = {}
    for note_id, stem, count, kind in NOTES:
        metadata[note_id], report[note_id] = extract_note(note_id, stem, count, kind)
        item = report[note_id]
        print(f"{note_id}: {item['matched_bullets']}/{item['source_bullets']} "
              f"vector bullets matched; {item['unmatched_bullets']} unmatched")
        first = metadata[note_id].get("1", [])
        print("  first page:", [(entry["depth"], entry["line_index"], entry["text"][:35])
                                 for entry in first[:3]])
    add_verified_core2_table_bullet(metadata, report)
    print("Core 2 page 70: visually verified second-table bullet assigned to native line 13")
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {OUTPUT.relative_to(ROOT)} and {REPORT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
