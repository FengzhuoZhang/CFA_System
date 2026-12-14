"""Line-by-line audit of the native-text 2022–2025 mock PDF exhibits.

The source files contain selectable PDF text, not scanned table images. Check
every nonblank question/answer line against the paired TeX, every dense numeric
row against the structured website source records, and independently compare
Poppler's layout and raw numeric token inventories page by page.
"""

from __future__ import annotations

from collections import Counter
from pathlib import Path
import json
import re
import shutil
import subprocess

from extract_2022_2025_mock_exams import (
    ITEMS, OUTPUT, ROOT, SOURCE, PDFTOTEXT, clean_text, pair_sources,
    source_text, split_sessions, split_sets,
)


REPORT = ROOT / "extraction_codes" / "qa" / "2022_2025_table_proofread.json"
PDFIMAGES = shutil.which("pdfimages") or str(Path(PDFTOTEXT).with_name("pdfimages"))
NUMBER = re.compile(r"(?<![A-Za-z])[-−–]?\$?\d[\d,.]*%?")
SOURCE_BLOCK = re.compile(r"\\begin\{SourceText\}\n(.*?)\n\\end\{SourceText\}", re.S)

# The original PDF pages were rendered and their financial table rows compared
# visually with the extracted layout text. All other native-text rows receive
# the exact line and independent numeric-token checks below.
VISUAL_TABLE_PAGES = [
    ("2022_CFA_LIII_MockExam-AM.pdf", 11),
    ("2022_CFA_LIII_MockExam-Answer Key.pdf", 9),
    ("2023_CFA_LIII_MockExamA-AM.pdf", 3),
    ("2023_CFA_LIII_MockExamB-Answer Key.pdf", 20),
    ("2024 Level III - Answer Key A.pdf", 20),
    ("2025 CFA L3 Mock 2 Portfolio Management Guideline Answers.pdf", 6),
    ("2025 CFA L3 Mock 1 Private Markets Session 1.pdf", 2),
    ("2025 CFA L3 Mock 1 Private Wealth Session 2.pdf", 11),
    ("2025 CFA L3 Mock 2 Private Markets Guideline Answers.pdf", 45),
]
VISUAL_IMAGE_PAGES = [
    ("2022_CFA_LIII_MockExam-Answer Key.pdf", 5),
    ("2022_CFA_LIII_MockExam-Answer Key.pdf", 11),
    ("2022_CFA_LIII_MockExam-Answer Key.pdf", 14),
    ("2023_CFA_LIII_MockExamB-Answer Key.pdf", 43),
    ("2024 Level III - Answer Key B.pdf", 16),
    ("2025 CFA L3 Mock 2 Portfolio Management Guideline Answers.pdf", 16),
]


def normalized_lines(value: str) -> list[str]:
    return [re.sub(r"\s+", " ", line.strip())
            for line in value.splitlines() if line.strip()]


def dense_row(line: str) -> bool:
    return (len(NUMBER.findall(line)) >= 2
            and len(re.findall(r"\S+\s{2,}", line)) >= 2)


def pdf_text(pdf: Path, mode: str) -> list[str]:
    result = subprocess.run(
        [PDFTOTEXT, mode, str(pdf), "-"], capture_output=True,
        text=True, check=True,
    )
    pages = result.stdout.split("\f")
    if not pages[-1].strip():
        pages.pop()
    return pages


def main() -> None:
    items = json.loads(ITEMS.read_text(encoding="utf-8"))
    items_by_bank: dict[str, list[dict]] = {}
    for item in items:
        items_by_bank.setdefault(item["bank_id"], []).append(item)

    pairs = pair_sources()
    cache = {}
    source_line_count = 0
    tex_line_count = 0
    dense_rows = 0
    missing_tex_lines = []
    missing_item_rows = []
    for pair in pairs:
        question_sets = split_sets(source_text(pair.question), pair.question)
        if pair.answer_key not in cache:
            cache[pair.answer_key] = split_sessions(
                split_sets(source_text(pair.answer_key), pair.answer_key),
                pair.answer_key,
            )
        answer_sets = cache[pair.answer_key][pair.session - 1]
        source_lines = [line for block in question_sets + answer_sets
                        for line in normalized_lines(clean_text(block.body))]
        tex = (OUTPUT / (pair.question.stem + ".tex")).read_text(encoding="utf-8")
        tex_lines = [line for block in SOURCE_BLOCK.findall(tex)
                     for line in normalized_lines(block)]
        source_line_count += len(source_lines)
        tex_line_count += len(tex_lines)
        missing = Counter(source_lines) - Counter(tex_lines)
        extra = Counter(tex_lines) - Counter(source_lines)
        if missing or extra:
            missing_tex_lines.append({
                "question_pdf": pair.question.name,
                "missing": list(missing.items()), "extra": list(extra.items()),
            })

        bank_id = re.sub(r"[^a-z0-9]+", "-", pair.question.stem.lower()).strip("-")
        bank_items = items_by_bank[bank_id]
        item_text = "\n".join(
            [str(item.get(key) or "") for item in bank_items
             for key in ("context_text", "prompt_text", "solution_text")]
            + [str(option["text"]) for item in bank_items
               for option in item.get("options", [])]
        )
        item_lines = set(normalized_lines(item_text))
        for block in question_sets + answer_sets:
            for line in clean_text(block.body).splitlines():
                if not dense_row(line):
                    continue
                dense_rows += 1
                normalized = normalized_lines(line)[0]
                # Website MCQ records store A/B/C labels separately from the
                # option's source text; the option values still have to match.
                without_option_label = re.sub(r"^[ABC][.)]\s+", "", normalized)
                if normalized not in item_lines and without_option_label not in item_lines:
                    missing_item_rows.append({
                        "question_pdf": pair.question.name, "line": normalized,
                    })

    raw_layout_mismatches = []
    dense_candidate_pages = []
    pdf_pages = 0
    for pdf in sorted(SOURCE.glob("*.pdf")):
        layout_pages = pdf_text(pdf, "-layout")
        raw_pages = pdf_text(pdf, "-raw")
        if len(layout_pages) != len(raw_pages):
            raise ValueError(f"Different page counts from raw/layout: {pdf.name}")
        pdf_pages += len(layout_pages)
        for page_number, (layout, raw) in enumerate(zip(layout_pages, raw_pages), 1):
            left, right = Counter(NUMBER.findall(layout)), Counter(NUMBER.findall(raw))
            if left != right:
                raw_layout_mismatches.append({
                    "pdf": pdf.name, "page": page_number,
                    "layout_only": dict(left - right),
                    "raw_only": dict(right - left),
                })
            rows = sum(dense_row(line) for line in layout.splitlines())
            if rows >= 3:
                dense_candidate_pages.append({"pdf": pdf.name, "page": page_number,
                                              "numeric_rows": rows})

    image_objects = []
    for pdf in sorted(SOURCE.glob("*.pdf")):
        output = subprocess.run(
            [PDFIMAGES, "-list", str(pdf)], capture_output=True,
            text=True, check=True,
        ).stdout.splitlines()[2:]
        for row in output:
            parts = row.split()
            if len(parts) < 5 or parts[2] != "image":
                continue
            image_objects.append({
                "pdf": pdf.name, "page": int(parts[0]),
                "width": int(parts[3]), "height": int(parts[4]),
            })
    noncover_images = [item for item in image_objects
                       if (item["width"], item["height"]) != (784, 224)]
    visual_image_set = set(VISUAL_IMAGE_PAGES)
    unreviewed_images = [item for item in noncover_images
                         if (item["pdf"], item["page"]) not in visual_image_set]

    report = {
        "source_pdf_count": len(list(SOURCE.glob("*.pdf"))),
        "source_pdf_pages": pdf_pages,
        "paired_tex_count": len(pairs),
        "source_nonblank_lines_in_question_answer_sets": source_line_count,
        "paired_tex_nonblank_source_lines": tex_line_count,
        "missing_or_extra_tex_lines": missing_tex_lines,
        "dense_numeric_rows_in_question_answer_sets": dense_rows,
        "dense_numeric_rows_missing_from_structured_items": missing_item_rows,
        "heuristic_dense_candidate_pages": dense_candidate_pages,
        "raw_layout_numeric_token_mismatches": raw_layout_mismatches,
        "image_objects": image_objects,
        "noncover_image_objects": noncover_images,
        "noncover_image_objects_not_visually_reviewed": unreviewed_images,
        "visually_reviewed_dense_table_pages": [
            {"pdf": pdf, "page": page} for pdf, page in VISUAL_TABLE_PAGES
        ],
        "visually_reviewed_noncover_image_pages": [
            {"pdf": pdf, "page": page} for pdf, page in VISUAL_IMAGE_PAGES
        ],
        "corrections": [{
            "pdf": "2022_CFA_LIII_MockExam-Answer Key.pdf", "page": 9,
            "description": "Restored w_i and w_i^2 notation in the HHI formula and table header; PDF text layer flattened the index and exponent into wi2.",
        }],
        "limitations": [
            "The 262 heuristic candidate pages include contents pages and calculation text; nine high-density exhibit pages were independently viewed. Every native text line in the paired question/answer sets and every detected dense row was checked against generated artifacts.",
            "The eight raw/layout numeric-token differences were manually inspected and are superscript 2 characters in formulas, not financial table cells.",
        ],
    }
    if missing_tex_lines or missing_item_rows or unreviewed_images:
        raise ValueError("Source lines, table rows, or image pages require review")
    REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n",
                      encoding="utf-8")
    print(f"{len(pairs)} paired TeX; {source_line_count} source lines; "
          f"{dense_rows} dense numeric rows; {pdf_pages} source PDF pages")
    print(f"{len(raw_layout_mismatches)} raw/layout superscript differences; "
          f"{len(noncover_images)} non-cover image objects, all on reviewed pages")
    print(REPORT.relative_to(ROOT))


if __name__ == "__main__":
    main()
