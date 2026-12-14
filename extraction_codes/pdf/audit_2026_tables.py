"""Inventory scanned 2026 exam tables and record visual proofreading status.

The OCR builder identifies spatial rows that look tabular. This report retains
each cell and source page for page-by-page checking. A page is marked verified
only when its cells were read directly against the PDF render.
"""

from __future__ import annotations

import json
from pathlib import Path

from build_2026_exam_tex import ROOT, PAIRS, TABLE_OVERRIDES, read_pages, rows, is_table_row

TARGET = ROOT / "extraction_codes" / "qa" / "2026_mock_table_audit.json"
REVIEWS = {}
for filename in ("2026_table_review_agent2.json", "2026_table_review_root.json"):
    path = TARGET.with_name(filename)
    if path.exists():
        REVIEWS.update({(item["bank_id"], item["page"]): item
                        for item in json.loads(path.read_text(encoding="utf-8"))})

# Explicit visual comparisons made against the source renders. The checks
# include every header and data cell named here, not merely the row count.
VERIFIED = {
    ("2026_mock_pp11", 2): {
        "cells": [
            ["", "Current CDS Spread", "CDS Effective Spread Duration"],
            ["5 years", "125 bps", "4.889"],
            ["10 years", "170 bps", "8.375"],
        ],
        "note": "Exhibit 1 checked cell by cell; corrected 10years to 10 years.",
    },
    ("2026_mock_pp11", 7): {
        "cells": [
            ["Product", "Current Composition (% of Total Product Revenue)",
             "Expected Composition (% of Total Product Revenue)"],
            ["Whole and term life insurance", "28%", "16%"],
            ["Universal life insurance", "31%", "23%"],
            ["Variable life insurance", "7%", "19%"],
            ["Fixed annuities", "19%", "13%"],
            ["Variable annuities", "15%", "29%"],
            ["Total", "100%", "100%"],
        ],
        "note": "Exhibit 1 header and six product rows checked cell by cell.",
    },
    ("2026_mock_pp11", 16): {
        "cells": [
            ["", "Fund 1", "Fund 2"],
            ["12-month total return", "−0.60%", "−0.52%"],
            ["Cash holdings", "0.12%", "2.13%"],
            ["Expense ratio", "0.05%", "0.08%"],
        ],
        "note": "Exhibit 1 header and three fund rows checked cell by cell.",
    },
    ("2026_mock_pp11", 19): {
        "cells": [
            ["Call Premium", "Call Delta", "Implied Call Volatility", "Exercise Price", "Put Premium", "Put Delta", "Implied Put Volatility"],
            ["$13.17", "0.991", "25%", "$40", "$0.31", "−0.062", "40%"],
            ["$8.45", "0.913", "26%", "$45", "$0.48", "−0.116", "30%"],
            ["$4.72", "0.697", "28%", "$50", "$1.26", "−0.287", "25%"],
            ["$2.59", "0.448", "32%", "$55", "$3.46", "−0.593", "23%"],
            ["$1.41", "0.247", "35%", "$60", "$7.14", "−0.865", "21%"],
        ],
        "note": "Seven-column options table checked cell by cell; removed stray OCR bar before Exercise Price.",
    },
    ("2026_mock_pp11", 24): {
        "cells": [
            ["Corner Portfolio", "Expected Nominal Return", "Standard Deviation"],
            ["1", "10.30%", "21.75%"],
            ["2", "9.60%", "17.50%"],
            ["3", "8.20%", "15.25%"],
        ],
        "note": "Exhibit 1 header and three corner portfolios checked cell by cell.",
    },
    ("2026_pp_06", 83): {
        "cells": [
            ["Trainee 1", "The Debt/Capital (or leverage) ratio is more relevant for analyzing high-yield issuers than investment-grade issuers."],
            ["Trainee 2", "The EBITDA/Interest Expense (or coverage) ratio is not suitable for analyzing firms with high cash flow variability."],
            ["Trainee 3", "The EBITDA/Total Assets (or leverage) ratio takes account of working capital changes."],
        ],
        "note": "Three statements checked against image; adjacent question text removed from table; answer B checked on page 84.",
    },
    ("2026_pp_06", 84): {
        "cells": [
            ["Rating category", "Current OAS", "Expected change in OAS",
             "Expected loss (POD × LGD)", "Effective spread duration"],
            ["A", "0.80%", "-0.20%", "0.05%", "6.0"],
            ["Baa", "1.25%", "-0.50%", "0.50%", "5.5"],
            ["Ba", "2.40%", "-0.38%", "0.80%", "4.5"],
        ],
        "note": "Five columns and three rating rows checked cell by cell; stray 'Assuming no change' moved back into the question.",
    },
}


def main() -> None:
    result = []
    for name, (answer_key, _) in PAIRS.items():
        pages = read_pages(answer_key)
        by_page = {}
        for row in rows(pages, answer_key):
            if is_table_row(row):
                by_page.setdefault(row.page, []).append(row)
        source_pdf = pages[0]["source_pdf"]
        for page_number in sorted(set(by_page) | {page for bank, page in VERIFIED if bank == name}):
            candidate_rows = by_page.get(page_number, [])
            record = {
                "bank_id": name,
                "source_pdf": source_pdf,
                "page": page_number,
                "candidate_rows": [
                    {"y": round(row.y, 4),
                     "cells": [part["text"].strip() for part in sorted(row.parts, key=lambda p: p["x"])]}
                    for row in candidate_rows],
            }
            check = VERIFIED.get((name, page_number))
            external = REVIEWS.get((name, page_number))
            if check:
                record.update({"status": "visually_verified", "verified_cells": check["cells"],
                               "review_note": check["note"]})
            elif name == "2026_mock_pp22" and page_number == 1:
                record.update({"status": "false_positive", "review_note": "Cover/header text, not a table."})
            elif external and external["status"] in {"false_positive", "not_a_table"}:
                record.update({"status": "false_positive", "review_note": external["review_note"]})
            elif external and external.get("verified_tables"):
                record.update({"status": "visually_verified",
                               "verified_tables": [table["cells"] for table in external["verified_tables"]],
                               "review_note": external["review_note"]})
            elif overrides := [table for table in TABLE_OVERRIDES
                               if table["key"] == answer_key and table["page"] == page_number]:
                record.update({"status": "visually_verified",
                               "verified_tables": [table["cells"] for table in overrides],
                               "review_note": "Every displayed header and cell transcribed from the source render; LaTeX and JSON use this override."})
            else:
                record.update({"status": "pending_visual_proofread",
                               "review_note": "Spatial OCR inventory only; cells require comparison with the scanned PDF."})
            result.append(record)
    TARGET.parent.mkdir(parents=True, exist_ok=True)
    TARGET.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{len(result)} candidate table pages; "
          f"{sum(item['status'] == 'visually_verified' for item in result)} visually verified")


if __name__ == "__main__":
    main()
