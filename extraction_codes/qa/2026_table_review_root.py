"""Line-by-line visual transcription of PP1 and PP6 scanned tables.

Each row below was checked against the source crop produced by
render_2026_table_crops.py. Running this file writes the review JSON consumed
by the 2026 exam builder's final table-proofreading pass.
"""

from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
INVENTORY = ROOT / "extraction_codes/qa/2026_mock_table_audit.json"
OUTPUT = ROOT / "extraction_codes/qa/2026_table_review_root.json"

# Multiple tables on one page are separate matrices. Cells follow visible
# columns, including a blank top-left header where the source has one.
TABLES = {
    ("2026_pp_01", 4): [[
        ["", "Advantage", "Disadvantage"],
        ["Approach 1", "Intuitive and simple in construction", "Historical data is subject to frequent revision"],
        ["Approach 2", "Structural changes are easily incorporated", "No clear mechanism for combining disparate information"],
        ["Approach 3", "Many factors included to approximate reality", "Require adequate measures for the real-world activities and relationships"],
    ]],
    ("2026_pp_01", 7): [[
        ["Expected inflation rate", "4%"],
        ["Target inflation rate", "3%"],
        ["Expected real GDP growth rate", "5%"],
        ["Trend real GDP growth rate", "3%"],
        ["Neutral real policy rate", "2%"],
    ]],
    ("2026_pp_01", 9): [[
        ["Country", "Monetary Policy and Fiscal Policy", "Bond Yields", "Yield Curve"],
        ["1", "Loose", "Low", "Steep"],
        ["2", "Tight", "High", "Flat to inverted"],
        ["3", "Becoming restrictive", "Rising", "Flattening from longest maturities inward"],
    ]],
    ("2026_pp_01", 13): [[
        ["", "Country 1", "Country 2", "Country 3"],
        ["Fiscal deficit to GDP", "3.5%", "3.9%", "4.5%"],
        ["Debt-to-GDP", "80%", "65%", "70%"],
        ["Annual real growth", "8%", "5%", "3.5%"],
        ["Foreign exchange reserve to short-term debt", "100%", "70%", "90%"],
    ]],
    ("2026_pp_01", 14): [[
        ["Factor", "Indicative guideline of weak economy", "Country 1", "Country 2", "Country 3"],
        ["Fiscal deficit to GDP", "Above 4%", "Positive", "Positive", "Negative"],
        ["Debt-to-GDP", "Exceed 70% - 80%", "Negative", "Positive", "Negative"],
        ["Annual real growth", "Less than 4%", "Positive", "Positive", "Negative"],
        ["Foreign exchange reserve to short-term debt", "Less than 100%", "Positive", "Negative", "Negative"],
    ]],
    ("2026_pp_01", 15): [[
        ["Correlation of US share market with global market", "0.60"],
        ["US market Sharpe ratio", "0.40"],
        ["Global market Sharpe ratio", "0.35"],
        ["Risk-free rate", "1.5%"],
    ]],
    ("2026_pp_01", 48): [[
        ["Expected Contribution to Total Return", "Portfolio 1", "Portfolio 2", "Portfolio 3"],
        ["Interest income", "25%", "25%", "40%"],
        ["Dividend income", "30%", "45%", "30%"],
        ["Long-term capital gains", "45%", "30%", "30%"],
    ]],
    ("2026_pp_06", 5): [[
        ["Sector", "Sector Return", "Sector Weight"],
        ["Financials", "8%", "20%"],
        ["Industrials", "3%", "45%"],
        ["Real Estate", "5%", "35%"],
    ]],
    ("2026_pp_06", 6): [[
        ["Sector", "Sector Return", "Sector Weight", "Contribution to Return"],
        ["Financials", "8%", "20%", "1.60%"],
        ["Industrials", "3%", "45%", "1.35%"],
        ["Real Estate", "5%", "35%", "1.75%"],
    ]],
    ("2026_pp_06", 21): [[
        ["", "Dividend Yield (%)", "Stock Price ($)", "Forward EPS ($)", "Sector Average P/E", "Forecasted EPS Growth (%)"],
        ["Stock 1", "2", "72", "6", "12", "2"],
        ["Stock 2", "0", "80", "4", "25", "5"],
        ["Stock 3", "7", "54", "3", "18", "4"],
    ]],
    ("2026_pp_06", 23): [[
        ["", "Dividend Yield (%)", "Stock Price ($)", "Forward EPS ($)", "Sector Average P/E", "Forecasted EPS Growth (%)"],
        ["Stock 1", "6", "51", "3", "17", "5"],
        ["Stock 2", "0", "72", "2", "20", "18"],
        ["Stock 3", "2", "84", "7", "12", "15"],
    ]],
    ("2026_pp_06", 25): [[
        ["", "EPS Growth", "Corporate Governance"],
        ["Company 1", "Faster", "Weaker"],
        ["Company 2", "Slower", "Weaker"],
        ["Company 3", "Slower", "Stronger"],
    ]],
    ("2026_pp_06", 29): [[
        ["", "Long Positions", "Short Positions"],
        ["Portfolio A", "120", "0"],
        ["Portfolio B", "130", "30"],
        ["Portfolio C", "0", "100"],
    ]],
    ("2026_pp_06", 32): [[
        ["", "Manager A", "Manager B"],
        ["Active Share", "0.73", "0.77"],
        ["Active Risk", "6.5%", "2.7%"],
        ["Number of Positions", "40", "36"],
    ]],
    ("2026_pp_06", 36): [[
        ["Active risk (%)", "3.0"],
        ["Information coefficient", "0.15"],
        ["Transfer coefficient", "0.6"],
        ["Expected active return (%)", "1.6"],
    ]],
    ("2026_pp_06", 40): [[
        ["", "Active Share", "Annualized Volatility (%)", "Expected Annualized Return (%)"],
        ["Product 1", "0.78", "19.2", "6.3"],
        ["Product 2", "0.77", "14.2", "6.2"],
        ["Product 3", "0.42", "14.1", "5.6"],
    ]],
    ("2026_pp_06", 41): [[
        ["", "Long Position", "Short Position", "Cash"],
        ["Portfolio 1", "130", "30", "0"],
        ["Portfolio 2", "90", "90", "100"],
        ["Portfolio 3", "40", "100", "160"],
    ]],
    ("2026_pp_06", 47): [[
        ["Benchmark", "Composition", "Duration"],
        ["1", "Investment grade corporate bond index", "5.1"],
        ["2", "High yield corporate bond index", "9.2"],
        ["3", "Sovereign bond index", "8.5"],
    ]],
    ("2026_pp_06", 50): [[
        ["", "Portfolio 1", "Portfolio 2", "Portfolio 3"],
        ["Market value", "$549,500", "$551,800", "$552,970"],
        ["Macaulay duration", "4.980", "5.040", "5.310"],
        ["Convexity", "84.170", "78.550", "79.850"],
    ]],
    ("2026_pp_06", 51): [[
        ["", "Portfolio 1", "Portfolio 2", "Portfolio 3"],
        ["Cash flow yield", "2.540%", "2.560%", "2.554%"],
        ["Money duration", "$1,541,350", "$1,542,250", "$1,541,900"],
        ["Convexity", "92.530", "98.732", "95.125"],
    ]],
    ("2026_pp_06", 62): [[
        ["Tenor (Years)", "Modified Duration", "Active Portfolio Position (in $ million)", "Index Portfolio Position (in $ million)"],
        ["2", "1.68", "30", "30"],
        ["5", "4.52", "40", "45"],
        ["10", "8.32", "30", "55"],
    ]],
    ("2026_pp_06", 63): [
        [
            ["Tenor", "Active key rate duration (a)", "Index key rate duration (b)"],
            ["2 Year", "1.68 × 30 / 100 = 0.504", "1.68 × 30 / 130 ≈ 0.388"],
            ["5 Year", "4.52 × 40 / 100 = 1.808", "4.52 × 45 / 130 ≈ 1.565"],
            ["10 Year", "8.32 × 30 / 100 ≈ 2.496", "8.32 × 55 / 130 = 3.520"],
        ],
        [
            ["Tenor (Years)", "Price", "Modified Duration", "Convexity"],
            ["2", "104.85", "1.906", "4.7"],
            ["6", "111.26", "5.378", "33.4"],
            ["12", "116.42", "10.251", "120.5"],
        ],
    ],
    ("2026_pp_06", 65): [[
        ["Tenor (Years)", "Coupon", "Yield", "Price", "Modified Duration", "Convexity"],
        ["2", "5.0%", "2.5%", "104.85", "1.906", "4.7"],
        ["6", "4.0%", "2.0%", "111.26", "5.378", "33.4"],
        ["12", "3.0%", "1.5%", "116.42", "10.251", "120.5"],
    ]],
    ("2026_pp_06", 66): [[
        ["Tenor (Years)", "Coupon", "Yield", "Price"],
        ["2", "5.5%", "4.0%", "102.86"],
        ["5", "4.2%", "3.1%", "105.06"],
        ["10", "3.5%", "2.6%", "107.88"],
    ]],
    ("2026_pp_06", 67): [[
        ["Portfolio", "Modified Duration", "Convexity"],
        ["Active (25/25/50)", "6.946", "69.8"],
        ["Index (Equally weighted)", "5.845", "52.9"],
    ]],
    ("2026_pp_06", 70): [[
        ["Time", "90-Day Country X Rate", "X/AUD Spot Rate"],
        ["Today", "6.5%", "5.80"],
        ["90 Days", "6.6%", "5.82"],
        ["180 Days", "6.7%", "5.85"],
        ["270 Days", "7.0%", "5.90"],
        ["360 Days", "–", "5.95"],
    ]],
    ("2026_pp_06", 71): [[
        ["Statistic", "Bullet Strategy", "Barbell Strategy"],
        ["Investment horizon (years)", "1.0", "1.0"],
        ["Average portfolio bond price in Year 0 (today)", "94.50", "96.00"],
        ["Average portfolio bond price in Year 1 (stable yield curve)", "98.00", "99.00"],
        ["Expected portfolio effective duration in Year 1", "5.00", "5.00"],
        ["Expected portfolio convexity in Year 1", "11.70", "38.00"],
        ["Expected change in euro zero-coupon yields", "−0.50%", "−0.50%"],
        ["Expected change in the EUR against the USD", "−0.40%", "−0.40%"],
    ]],
    ("2026_pp_06", 86): [[
        ["Rating Category", "Current OAS", "Expected Loss (POD × LGD)", "Effective Spread Duration"],
        ["A", "1.5%", "0.2%", "4.0"],
        ["BBB", "2.0%", "0.8%", "5.0"],
        ["BB", "3.5%", "2.8%", "6.0"],
    ]],
}

NOT_TABLE = {
    ("2026_pp_01", page) for page in (1, 12, 22, 43)
} | {
    ("2026_pp_06", page) for page in (1, 11, 28, 43, 57, 73, 93)
}
MATH_ONLY = {
    ("2026_pp_06", 64): "Formula in prose, not a table; source visibly has (ΔYield)^2.",
    ("2026_pp_06", 106): "Formula in prose, not a table; source B calculation visibly has 10^4. Source C calculation appears to print 104 without superscript.",
}
ALREADY_REVIEWED_BY_BUILDER = {("2026_pp_06", 83), ("2026_pp_06", 84)}


def main() -> None:
    inventory = json.loads(INVENTORY.read_text(encoding="utf-8"))
    selected = [row for row in inventory if row["bank_id"] in {"2026_pp_01", "2026_pp_06"}]
    review = []
    for row in selected:
        key = row["bank_id"], row["page"]
        if key in TABLES:
            # Vision y uses the PDF's bottom edge as zero. OCR table rows on
            # page 63 belong to two distinct tables; all other pages here have
            # one. Bounds identify the matching OCR block for the builder.
            candidates = row["candidate_rows"]
            if key == ("2026_pp_01", 48):
                candidates = [candidate for candidate in candidates
                              if not candidate["cells"][0].startswith("【必修】")]
            candidate_groups = ([candidates[:4], candidates[4:]]
                                if key == ("2026_pp_06", 63) else [candidates])
            verified_tables = []
            for cells, candidates in zip(TABLES[key], candidate_groups, strict=True):
                ys = [float(candidate["y"]) for candidate in candidates]
                verified_tables.append({
                    "top": round(min(1.0, max(ys) + (0.04 if key == ("2026_pp_01", 48) else 0.025)), 4),
                    "bottom": round(max(0.0, min(ys) - 0.025), 4),
                    "cells": cells,
                })
            review.append({"bank_id": key[0], "source_pdf": row["source_pdf"], "page": key[1],
                           "status": "visually_verified", "verified_tables": verified_tables,
                           "review_note": "Every visible table row and column compared with source scan."})
        elif key in NOT_TABLE or key in MATH_ONLY:
            review.append({"bank_id": key[0], "source_pdf": row["source_pdf"], "page": key[1],
                           "status": "not_a_table", "verified_tables": [],
                           "review_note": MATH_ONLY.get(key, "Section header falsely classified as a table.")})
        elif key in ALREADY_REVIEWED_BY_BUILDER:
            review.append({"bank_id": key[0], "source_pdf": row["source_pdf"], "page": key[1],
                           "status": "source_agent_verified", "verified_tables": [],
                           "review_note": "Source extraction agent already transcribed and visually checked this table."})
        else:
            raise ValueError(f"Unreviewed assigned page: {key}")
    OUTPUT.write_text(json.dumps(review, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {len(review)} page records and "
          f"{sum(len(t['cells']) for r in review for t in r['verified_tables'])} verified rows to {OUTPUT}")


if __name__ == "__main__":
    main()
