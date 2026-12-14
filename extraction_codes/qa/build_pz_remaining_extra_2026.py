"""Visual proofread of three PZ answer-table spans crossing PDF pages.

Source images: Alternative-Core pages 6–7; CME-Core pages 9–10, 20–21.
All cell text below was compared line by line with the scanned originals.
"""

from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "extraction_codes/qa/pz_remaining_extra_2026.json"
regions: list[dict] = []
tables: list[dict] = []


def region(file: str, page: int, top: float, bottom: float,
           rows: list[list[str]], note: str) -> None:
    assert 0 <= bottom < top <= 1
    assert all(row for row in rows)
    regions.append({"file_contains": file, "page": page,
                    "top_y": top, "bottom_y": bottom,
                    "rows": rows, "note": note})


region("Alternative-Core", 6, .50, .085, [
    ["Determine which potential investment vehicle best meets Ælfheah's investment considerations (circle one)",
     "Justify your response", "Explain why the other investments do not meet the considerations"],
    ["Publicly traded US REIT",
     "The publicly traded US REIT offers tax advantages to Ælfheah from the depreciation of its US real estate assets. The depreciation would help offset income received on those assets. In addition, the REIT would not require an in-house management team; thus, Ælfheah can maintain low overhead costs.",
     ""],
    ["Relative value hedge fund", "",
     "The relative value hedge fund is unlikely to be a tax-efficient strategy for Ælfheah. This tax"],
], "Answer grid begins after red Answer label. Last hedge-fund cell continues on page 7.")

region("Alternative-Core", 7, .91, .51, [
    ["Relative value hedge fund (continued)", "",
     "inefficiency is seen frequently with many hedge fund strategies, especially those funds and fund companies where tax-exempt investors dominate the client base. The fund manager may be insensitive to tax considerations for a taxable investor such as Ælfheah."],
    ["Tax-efficient angel investment", "",
     "The tax-efficient angel investment is a specialized investment that will require a highly customized investment approach. Researching and managing this type of investment will require an in-house team to locate and supervise these more specialized investments. Adding these resources would increase overhead costs and violate the IC's investment consideration of maintaining low overhead costs."],
], "Only the top answer grid; the separate alternative-investment summary infographic lower on page 7 remains covered by root audit table_index 2.")

region("CME-Core", 9, .28, .105, [
    ["Discuss strengths and weaknesses of the economic forecasting approaches used by Cambo and the chief economist", "", ""],
    ["", "Cambo's Forecasting Approach", "Chief Economist's Forecasting Approach"],
    ["Strengths",
     "The leading indicator-based approach is simple since it requires following a limited number of economic/financial",
     "Econometric models can be quite robust and can examine impact of many potential variables. New data may be collected and"],
], "Filled answer table begins below Correct Answer. Both strengths cells continue on page 10; blank response template above is intentionally untouched.")

region("CME-Core", 10, .91, .49, [
    ["Strengths (continued)",
     "variables. Can focus on individual or composite variables that are readily available and easy to track. Focuses on identifying/forecasting turning points in the business cycle.",
     "consistently used within models to quickly generate output. Models are useful for simulating effects of changes in exogenous variables. Imposes discipline and consistency on the forecaster and challenges modeler to reassess prior view based on model results."],
    ["Weaknesses",
     "Data subject to frequent revisions resulting in 'look-ahead' bias. 'Current' data not reliable as input for historical analysis. Overfitted in sample; likely overstates forecast accuracy. Can provide false signals on the economic outlook. May provide little more than binary directional guidance (no/yes).",
     "Models are complex and time consuming to formulate. Requires future forecasts for the exogenous variables, which increases the estimation error for the model. Model may be mis-specified, and relationships among variables may change over time. Models may give a false sense of precision. Models perform badly at forecasting turning points."],
], "Entire continuation grid; prose for question 3.3 begins below the .49 cutoff and must be retained.")

region("CME-Core", 20, .54, .425, [
    ["Risk-free interest rate (1-year, incorporating 0.6% inflation expectation)", "1.0%"],
    ["Term premium (10-year vs. 1-year government bond)", "1%"],
    ["10-year BBB credit premium (over 10-year government bond)", "75bp"],
    ["Estimated liquidity premium on 10-year corporate bonds", "55bp"],
], "Input exhibit. OCR table_index 1 previously swallowed the following 'Using only the information given' prompt; this bounded region preserves that prompt.")

region("CME-Core", 20, .235, .085, [
    ["Security", "Risk-free interest rate (nominal) (%)", "+", "Premiums (%)", "=", "Expected annual fixed-income return (%)"],
    ["1-year government bond", "1", "+", "0", "=", "1"],
    ["10-year government bond", "1", "+", "1", "=", "2"],
], "Answer A table. The 'government bond' label continues at top of page 21; combined here with the preceding '10-year' source fragment.")

region("CME-Core", 21, .905, .84, [
    ["10-year corporate bond", "1", "+", "1+0.75+0.55", "=", "3.3"],
], "Final row of Answer A table. Topmost 'government bond' text belongs to the prior row and is included in the page-20 transcription. Following expected-return calculation starts below .84.")

region("CME-Core", 21, .23, .12, [
    ["One-year nominal risk-free interest rate", "2.2%"],
    ["Term premium (five-year vs. one-year US government bond)", "75bps"],
    ["Five-year BB credit premium (over five-year US government bond)", "50bps"],
    ["Estimated liquidity premium on five-year corporate bonds", "30bps"],
], "Separate Exhibit 2 lower on page 21; bounds stop before the following question prompt. A region avoids table-index shifts caused by the earlier answer-continuation region.")


def main() -> None:
    assert {(r["file_contains"], r["page"]) for r in regions} == {
        ("Alternative-Core", 6), ("Alternative-Core", 7),
        ("CME-Core", 9), ("CME-Core", 10),
        ("CME-Core", 20), ("CME-Core", 21),
    }
    data = {
        "purpose": "Visual, cell-by-cell proofreading of three PZ answer-table spans crossing page boundaries",
        "reviewed_pages": [
            {"file_contains": "Alternative-Core", "pages": [6, 7]},
            {"file_contains": "CME-Core", "pages": [9, 10, 20, 21]},
        ],
        "tables": tables,
        "regions": regions,
        "false_positives": [],
    }
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {OUT}: {len(regions)} bounded table regions and "
          f"{len(tables)} indexed table, "
          f"{sum(len(x['rows']) for x in regions+tables)} reviewed rows")


if __name__ == "__main__":
    main()
