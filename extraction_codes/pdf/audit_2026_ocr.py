"""Audit reproducible 2026 English OCR corrections and MCQ option labels.

The report measures targeted, source-aware normalization. It does not claim a
full editorial proofread of all 584 scanned source pages.
"""

from __future__ import annotations

from collections import Counter
import json
from pathlib import Path
import re

import build_2026_exam_tex as builder


ROOT = Path(__file__).resolve().parents[2]
REPORT = ROOT / "extraction_codes/qa/2026_ocr_proofread_report.json"


def main() -> None:
    bank_counts = {}
    substitutions = Counter()
    explanation_labels = 0
    manual_lines = 0
    for bank, (answer_key, _) in builder.PAIRS.items():
        changed = 0
        total = 0
        for page in builder.read_pages(answer_key):
            for line in page["lines"]:
                total += 1
                original = line["text"]
                manual = builder.MANUAL_TEXT_CORRECTIONS.get(
                    (answer_key, page["page"], original.strip()), original)
                if manual != original:
                    manual_lines += 1
                corrected = builder.correct_ocr_text(manual)
                if corrected != original:
                    changed += 1
                if re.match(r"^[ABC]\s*[.:!]?\s*(?:lIncorrect|[Il]?ncorrect|Correct)\b",
                            manual, flags=re.I) and corrected != manual:
                    explanation_labels += 1
                for token in builder.OCR_WORD_PATTERN.findall(manual):
                    substitutions[token.lower()] += 1
        bank_counts[bank] = {"answer_pdf_ocr_lines": total,
                             "corrected_lines": changed}

    items = json.loads(builder.ITEMS.read_text(encoding="utf-8"))
    extraction_report = json.loads(builder.QA.read_text(encoding="utf-8"))
    tex_paths = {name: ROOT / extraction_report[name]["output"]
                 for name in builder.PAIRS}
    issues = []
    graded = 0
    explicit = 0
    for name in builder.PAIRS:
        source = tex_paths[name].read_text(encoding="utf-8")
        chunks = [chunk for chunk in re.split(
            r"(?=\\subsection\*\{Question \d+\})", source)
            if chunk.startswith(r"\subsection*{Question ")]
        bank_items = [item for item in items if item["bank_id"] == name]
        if len(chunks) != len(bank_items):
            issues.append(f"{name}: TeX/JSON question count differs")
            continue
        for item, chunk in zip(bank_items, chunks):
            if item["correct_key"] is None:
                continue
            graded += 1
            question = chunk.split("答案解析", 1)[0]
            labels = re.findall(r"\\noindent \\textbf\{([ABC])\.\}", question)
            if labels != ["A", "B", "C"]:
                issues.append(f"{item['id']}: expected A/B/C, found {labels}")
            else:
                explicit += 3
    for text in tex_paths.values():
        source = text.read_text(encoding="utf-8")
        for bad in ("lncorrect", "Dps", "GlPS", "GlPs", " ouy ", " yleld "):
            if bad in source:
                issues.append(f"{text.name}: remaining {bad!r}")
    report = {
        "purpose": "Targeted source-aware OCR correction across 10 scanned 2026 mock and practice-pack PDFs",
        "source_pages": 584,
        "visual_source_spot_checks": [
            "2026mock_pm_pp11 answer PDF pages 2–4 (bps, option B, Correct/Incorrect, by)",
            "2026 practice-pack 6 pages 64, 84, 106 (formula exponents, answer labels, basis-point calculation)",
        ],
        "scope_limit": "Recurring unambiguous OCR confusions and choice labels; not a full prose proofread of every page",
        "by_bank": bank_counts,
        "manual_exact_line_corrections": manual_lines,
        "recurring_word_hits": dict(substitutions.most_common()),
        "explanation_labels_normalized": explanation_labels,
        "paired_items": len(items),
        "graded_mcqs": graded,
        "explicit_tex_option_labels": explicit,
        "issues": issues,
    }
    REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {REPORT}: {sum(x['corrected_lines'] for x in bank_counts.values())} "
          f"corrected OCR lines, {explicit} explicit MCQ choice labels, {len(issues)} issues")
    if issues:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
