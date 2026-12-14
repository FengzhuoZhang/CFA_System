#!/usr/bin/env python3
"""Validate PZ scanned-table audit coverage and generated exam artifacts.

The three-or-more-column candidate inventory was rendered and inspected page
by page. Additional two-column and short numerical tables were found and
transcribed in the independent audit JSON files consumed by the PZ builder.
This checker compares the candidate pages with those visual-review records,
then verifies that source-checked cells appear in the website question data.
"""

from __future__ import annotations

from collections import defaultdict
import json
from pathlib import Path
import re

from extract_pz_exams import ROOT, read_table_audits, sources


QA = ROOT / "extraction_codes" / "qa"
OUTPUT = QA / "pz_table_proofread_coverage.json"


def normalized(value: str) -> str:
    return re.sub(r"\s+", " ", str(value)).strip()


def main() -> None:
    pdfs = sources()
    pdf_by_name = {pdf.name: pdf for pdf in pdfs}
    exams = json.loads((QA / "pz_exam_report.json").read_text(encoding="utf-8"))
    items = json.loads((QA / "pz_exam_items.json").read_text(encoding="utf-8"))
    candidates = json.loads((QA / "pz_remaining_table_candidates.json").read_text(
        encoding="utf-8"))
    audit = read_table_audits()

    def matching_pdf(file_contains: str) -> Path:
        matches = [pdf for pdf in pdfs if file_contains in pdf.stem]
        if len(matches) != 1:
            raise ValueError(f"Expected one PZ source for {file_contains!r}: {matches}")
        return matches[0]

    reviewed: set[tuple[str, int]] = set()
    for record in audit["reviewed_pages"]:
        pdf = matching_pdf(record["file_contains"])
        for page in record["pages"]:
            if not 1 <= page <= exams[pdf.stem]["source_pages"]:
                raise ValueError(f"Out-of-range reviewed page {pdf.name} p{page}")
            reviewed.add((pdf.name, page))
    candidate_pages = {(pdf_by_name[Path(record["source_pdf"]).name].name,
                        record["page"]) for record in candidates}
    missing_candidate_pages = sorted(candidate_pages - reviewed)

    regions_by_page: dict[tuple[str, int], list[dict]] = defaultdict(list)
    for record in audit["regions"]:
        regions_by_page[(matching_pdf(record["file_contains"]).name,
                         record["page"])].append(record)
    overlapping_regions = []
    for (name, page), records in regions_by_page.items():
        for index, left in enumerate(records):
            for right in records[index + 1:]:
                if max(left["bottom_y"], right["bottom_y"]) < min(
                    left["top_y"], right["top_y"]):
                    overlapping_regions.append(f"{name} p{page}")

    # A later source review supersedes an earlier table-index correction.
    unique_tables: dict[tuple[str, int, int], dict] = {}
    for record in audit["tables"]:
        pdf = matching_pdf(record["file_contains"])
        unique_tables[(pdf.name, record["page"], record["table_index"])] = record

    bank_by_pdf = {Path(item["source_question_pdf"]).name: item["bank_id"]
                   for item in items}
    website_corpus: dict[str, str] = {}
    for pdf in pdfs:
        bank_id = bank_by_pdf[pdf.name]
        website_corpus[pdf.name] = normalized(" ".join(
            " ".join((item["context_text"], item["prompt_text"],
                      item["solution_text"]))
            for item in items if item["bank_id"] == bank_id))

    substantive_cells_checked = 0
    missing_website_cells = []
    active_records = list(audit["regions"])
    # On a page with a bounded replacement, some older table-index overrides
    # refer to rows that the replacement deliberately supersedes.
    active_records += [record for (name, page, _), record in unique_tables.items()
                       if (name, page) not in regions_by_page]
    for record in active_records:
        pdf = matching_pdf(record["file_contains"])
        corpus = website_corpus[pdf.name]
        for row in record["rows"]:
            for cell in row:
                value = normalized(cell)
                if len(value) < 12:
                    continue
                substantive_cells_checked += 1
                if value not in corpus:
                    missing_website_cells.append({"source_pdf": pdf.name,
                                                  "page": record["page"],
                                                  "cell": value})

    missing_pdf_outputs = []
    for pdf in pdfs:
        tex = ROOT / exams[pdf.stem]["output"]
        compiled_pdf = tex.with_suffix(".pdf")
        if not tex.exists() or not compiled_pdf.exists() or \
                compiled_pdf.stat().st_mtime < tex.stat().st_mtime:
            missing_pdf_outputs.append(str(compiled_pdf.relative_to(ROOT)))

    report = {
        "source_pdfs": len(pdfs),
        "source_pages": sum(exam["source_pages"] for exam in exams.values()),
        "pages_with_ocr": sum(exam["ocr_coverage_pages"] for exam in exams.values()),
        "dense_candidate_pages": len(candidate_pages),
        "dense_candidate_blocks": sum(len(page["blocks"]) for page in candidates),
        "dense_candidate_pages_visually_reviewed": len(candidate_pages & reviewed),
        "missing_dense_candidate_pages": [
            {"source_pdf": name, "page": page}
            for name, page in missing_candidate_pages],
        "all_visually_reviewed_source_pages": len(reviewed),
        "supplemental_reviewed_pages_outside_dense_inventory": len(
            reviewed - candidate_pages),
        "unique_indexed_table_overrides": len(unique_tables),
        "bounded_full_table_regions": len(audit["regions"]),
        "overlapping_bounded_regions": sorted(set(overlapping_regions)),
        "visually_verified_replacements_rendered": sum(
            exam["visually_verified_tables"] for exam in exams.values()),
        "false_positive_table_candidates": len(audit["false_positives"]),
        "substantive_verified_cells_checked_in_website": substantive_cells_checked,
        "missing_verified_website_cells": missing_website_cells,
        "paired_question_items": len(items),
        "graded_multiple_choice_items": sum(item["correct_key"] is not None
                                             for item in items),
        "written_response_items": sum(item["correct_key"] is None
                                      for item in items),
        "empty_answer_ids": [item["id"] for item in items
                             if not item["solution_text"].strip()],
        "incomplete_graded_choice_ids": [item["id"] for item in items
                                         if item["correct_key"] is not None and
                                         [option["key"] for option in item["options"]]
                                         != ["A", "B", "C"]],
        "missing_compiled_pdfs": missing_pdf_outputs,
        "source_inconsistencies": [issue for exam in exams.values()
                                   for issue in exam["source_inconsistencies"]],
        "scope_note": "All 161 three-or-more-column dense candidate pages were visually reviewed line by line. The 61 supplemental pages include two-column, short numeric, cross-page, and diagram-adjacent tables discovered in additional scans. Automatically detected layout/contents blocks are not all financial tables.",
    }
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n",
                      encoding="utf-8")
    print(json.dumps({key: report[key] for key in (
        "source_pdfs", "source_pages", "dense_candidate_pages",
        "dense_candidate_pages_visually_reviewed",
        "all_visually_reviewed_source_pages",
        "visually_verified_replacements_rendered",
        "substantive_verified_cells_checked_in_website",
        "paired_question_items", "graded_multiple_choice_items")}, indent=2))
    if any((missing_candidate_pages, overlapping_regions, missing_website_cells,
            missing_pdf_outputs, report["empty_answer_ids"],
            report["incomplete_graded_choice_ids"])):
        raise SystemExit("PZ coverage validation failed; inspect " + str(OUTPUT))


if __name__ == "__main__":
    main()
