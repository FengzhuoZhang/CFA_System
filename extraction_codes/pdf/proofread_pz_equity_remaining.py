"""Verified PZ Equity table rows from eighteen rendered source pages.

Run after inspecting the scanned pages to emit the independently reviewed
override file consumed by extract_pz_exams.py.
"""

from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "extraction_codes/qa/pz_remaining_equity_agent2.json"
PATHWAY = "Equity-Pathway"
CORE = "Equity-Core"
PAGES = [5, 7, 8, 12, 13, 15, 16, 17, 22, 33, 37, 38, 40, 42, 43, 44, 45]


def table(file_contains: str, page: int, table_index: int,
          rows: list[list[str]]) -> dict:
    assert rows and len({len(row) for row in rows}) == 1
    return {"file_contains": file_contains, "page": page,
            "table_index": table_index, "rows": rows}


def region(page: int, top_y: float, bottom_y: float,
           rows: list[list[str]]) -> dict:
    assert 1 >= top_y > bottom_y >= 0
    assert rows and len({len(row) for row in rows}) == 1
    return {"file_contains": PATHWAY, "page": page,
            "top_y": top_y, "bottom_y": bottom_y, "rows": rows}


def main() -> None:
    tables = [
        table(PATHWAY, 5, 1, [
            ["", "Fund A", "Fund B", "Fund C", "S&P 500"],
            ["Market cap ($ billions)", "$72", "$18", "$13", "$48"],
            ["P/E", "24.5x", "27.2x", "13.8x", "17.2x"],
            ["Dividend yield", "1.6%", "1.9%", "2.8%", "2.1%"],
            ["Trailing 12-month EPS growth", "14%", "18%", "3%", "7%"],
            ["Trailing 12-month price return", "6%", "25%", "12%", "9%"],
            ["Debt-to-equity ratio", "40%", "50%", "10%", "35%"],
        ]),
        table(PATHWAY, 7, 1, [
            ["Asset Class", "Benchmark Index", "Policy Weight"],
            ["Canadian equity", "S&P/TSX 60", "40.0%"],
            ["US equity", "S&P 500", "15.0%"],
            ["International developed markets equity", "MSCI EAFE", "15.0%"],
            ["Canadian bonds", "DEX Universe", "30.0%"],
            ["Total portfolio", "", "100.0%"],
        ]),
        table(PATHWAY, 8, 1, [
            ["Equity Benchmark", "ETF Ticker", "Number of Constituents",
             "P/B", "P/E", "Fund Expense Ratio"],
            ["S&P/TSX 60", "XIU", "60", "2.02", "17.44", "0.18%"],
            ["S&P 500", "SPY", "506", "1.88", "15.65", "0.10%"],
            ["MSCI EAFE", "EFA", "933", "2.13", "18.12", "0.33%"],
        ]),
        table(PATHWAY, 12, 1, [
            ["", "Portfolio 1", "Portfolio 2", "Portfolio 3", "Index Fund"],
            ["Fees", "0.10%", "0.09%", "0.07%", "0.03%"],
            ["Cash holdings", "6.95%", "3.42%", "2.13%", "0.51%"],
        ]),
        table(PATHWAY, 13, 1, [
            ["", "Manager A", "Manager B", "Manager C"],
            ["Benchmark", "S&P 500", "S&P 500", "S&P 500"],
            ["Number of holdings: fund/index", "498/500", "504/500", "475/500"],
            ["Dividends reinvested", "Next day", "Same day", "Next day"],
            ["Management fee (in basis points)", "12", "15", "10"],
            ["Rebalance", "Quarterly", "Quarterly", "Quarterly"],
            ["Reconstitution", "Quarterly", "Quarterly", "Semi-Annually"],
        ]),
        table(PATHWAY, 15, 1, [
            ["Sector", "Sector Returns", "Foundation Sector Weights",
             "Benchmark Sector Weights"],
            ["Information technology", "10.75%", "18.71%", "19.06%"],
            ["Consumer staples", "12.31%", "16.52%", "16.10%"],
            ["Energy", "8.63%", "9.38%", "9.53%"],
            ["Utilities", "-3.92%", "8.76%", "8.25%"],
            ["Financials", "7.05%", "6.89%", "6.62%"],
        ]),
        table(PATHWAY, 17, 1, [
            ["Factor", "River Valley Weight (A)", "River Valley Return (B)",
             "Benchmark Weight (C)", "Benchmark Return (D)",
             "River Valley Contribution (E)", "Benchmark Contribution (F)",
             "Total Effect (G)", "Factor Weight", "Security Selection"],
            ["Growth", "0.22", "7.9%", "0.25", "7.9%", "1.74%",
             "1.98%", "-0.24%", "-0.24%", ""],
            ["Value", "0.19", "5.2%", "0.19", "5.2%", "0.99%",
             "0.99%", "0.00%", "", ""],
            ["Quality", "0.29", "6.7%", "0.26", "6.7%", "1.94%",
             "1.74%", "0.20%", "0.20%", ""],
            ["Momentum", "0.30", "3.9%", "0.30", "4.5%", "1.17%",
             "1.35%", "-0.18%", "", "-0.18%"],
            ["Total", "1.00", "", "1.00", "", "5.84%",
             "6.06%", "-0.22%", "-0.04%", "-0.18%"],
        ]),
        table(PATHWAY, 22, 2, [
            ["Stock Pair", "Current Price Ratio Compared with Long-Term Average",
             "Historical Price Ratio Relationship",
             "Historical Correlation between Returns"],
            ["1 and 2", "Not significantly different", "Mean reverting", "High"],
            ["3 and 4", "Significantly different", "Mean reverting", "High"],
            ["5 and 6", "Significantly different", "Not mean reverting", "Low"],
        ]),
        table(PATHWAY, 33, 1, [
            ["Factor Sources of Performance over 15 years",
             "Market", "Russell 1000 Value (Benchmark)", "MFC Value Fund"],
            ["Market", "0.71%", "0.59%", "0.50%"],
            ["Size", "0.0%", "-0.04%", "0.02%"],
            ["Value", "0.0%", "0.08%", "0.11%"],
            ["Momentum", "0.0%", "0.08%", "0.05%"],
            ["Alpha (non-factor related)", "0.0%", "-0.05%", "-0.05%"],
            ["Total monthly performance", "0.71%", "0.66%", "0.63%"],
        ]),
        table(PATHWAY, 37, 1, [
            ["Manager constraints", "Fund X", "Fund Y", "Fund Z"],
            ["Target active risk", "8%", "7%", "4%"],
            ["Max. sector deviations", "1%", "15%", "10%"],
            ["Max. risk contribution, single security", "4%", "2%", "1%"],
        ]),
        table(PATHWAY, 37, 2, [
            ["Fund Name", "Blue", "Ash", "March"],
            ["Sharpe ratio", "1.11", "0.90", "0.92"],
            ["Annualized active risk", "5.5%", "6.0%", "3.2%"],
        ]),
        table(PATHWAY, 38, 1, [
            ["Active Share", "0.41", "0.48", "0.75"],
            ["Number of securities", "340", "290", "140"],
            ["Annualized portfolio volatility", "11.5%", "14.7%", "14.9%"],
            ["Covariance with Amity Fund", "Low", "High", "Low"],
        ]),
        table(PATHWAY, 40, 1, [
            ["Measure", "Source selection", "Explanation"],
            ["i. Active risk", "Low; High (selected)",
             "The previous manager generally held a concentrated portfolio of less than 60 stocks, "
             "which was significantly less than the number of stocks in the benchmark. "
             "A concentrated portfolio tends to have high active risk (typically 8-12% or higher). "
             "Active risk, which is driven by the differences between the security weights in the "
             "portfolio and the security weights in the benchmark, increases when a portfolio "
             "becomes more uncorrelated with its benchmark."],
            ["ii. Active Share", "Low; High (selected)",
             "Given the relatively small number of stocks (less than 60) held in the previous "
             "manager's portfolio and lack of diversification, the former manager exhibited "
             "characteristics of a concentrated stock picker. A concentrated portfolio tends "
             "to have high Active Share, typically above 0.90."],
        ]),
        table(PATHWAY, 42, 1, [
            ["Fund Name", "Blue", "Ash", "March"],
            ["Sharpe ratio", "1.11", "0.90", "0.92"],
            ["Annualized active risk", "5.5%", "6.0%", "3.2%"],
            ["Active Share", "0.41", "0.48", "0.75"],
            ["Number of securities", "340", "290", "140"],
            ["Annualized portfolio volatility", "11.5%", "14.7%", "14.9%"],
            ["Covariance with Amity Fund", "Low", "High", "Low"],
        ]),
        table(PATHWAY, 42, 2, [
            ["", "Legends Fund", "Kingston Fund"],
            ["# of Securities", "40", "120"],
            ["Active risk (annualized)", "4.9%", "4.7%"],
        ]),
        table(PATHWAY, 43, 1, [
            ["Active share (average)", "0.88", "0.38"],
            ["Volatility (annualized)", "14.1%", "14.2%"],
            ["Maximum drawdown", "22.7%", "21.2%"],
            ["Total return (annualized)", "11.3%", "7.9%"],
            ["Management fee", "75 basis points", "75 basis points"],
        ]),
        table(PATHWAY, 43, 2, [
            ["Factor Risk Contribution", "Legends Fund", "Kingston Fund"],
            ["Market", "99.5%", "83.2%"],
            ["Size", "1.3%", "7.2%"],
            ["Value", "7.7%", "-2.2%"],
            ["Momentum", "-0.4%", "-0.2%"],
            ["Quality", "-12.2%", "-0.2%"],
            ["Unexplained", "4.1%", "12.2%"],
            ["Total", "100.0%", "100.0%"],
        ]),
        table(CORE, 11, 1, [
            ["", "Manager A", "Manager B", "Manager C"],
            ["Benchmark", "S&P 500", "S&P 500", "S&P 500"],
            ["Number of holdings: fund/index", "498/500", "504/500", "475/500"],
            ["Dividends reinvested", "Next day", "Same day", "Next day"],
            ["Management fee (in basis points)", "12", "15", "10"],
            ["Rebalance", "Quarterly", "Quarterly", "Quarterly"],
            ["Reconstitution", "Quarterly", "Quarterly", "Semi-Annually"],
        ]),
    ]
    regions = [
        region(16, 0.890, 0.655, [
            ["Sector", "Sector Return (A)", "US Large-Cap Core Sector Weight (B)",
             "Contribution to Return (C) = (A) × (B)",
             "Large-Cap Benchmark Sector Weight (D)",
             "Contribution to Return (E) = (A) × (D)",
             "Attribution Difference (F) = (C) - (E)"],
            ["Information technology", "10.75%", "18.71%", "2.01%",
             "19.06%", "2.05%", "-0.04%"],
            ["Consumer staples", "12.31%", "16.52%", "2.03%",
             "16.10%", "1.98%", "0.05%"],
            ["Energy", "8.63%", "9.38%", "0.81%",
             "9.53%", "0.82%", "-0.01%"],
            ["Utilities", "-3.92%", "8.76%", "-0.34%",
             "8.25%", "-0.32%", "-0.02%"],
            ["Financials", "7.05%", "6.89%", "0.49%",
             "6.62%", "0.47%", "0.02%"],
        ]),
        region(16, 0.445, 0.315, [
            ["Factor", "River Valley Fund Weight", "River Valley Fund % Return",
             "River Valley Fund # of Stocks", "Benchmark Portfolio Weight",
             "Benchmark Portfolio % Return", "Benchmark Portfolio # of Stocks"],
            ["Growth", "0.22", "7.9", "23", "0.25", "7.9", "23"],
            ["Value", "0.19", "5.2", "27", "0.19", "5.2", "27"],
            ["Quality", "0.29", "6.7", "20", "0.26", "6.7", "20"],
            ["Momentum", "0.30", "3.9", "24", "0.30", "4.5", "30"],
            ["Total", "1.00", "5.84", "94", "1.00", "6.06", "100"],
        ]),
        region(44, 0.690, 0.555, [
            ["Exhibit 2. Selected Data for Fund 1", "", "", "", ""],
            ["Factor", "Market", "Size", "Value", "Momentum"],
            ["Coefficient", "1.080", "0.098", "-0.401", "0.034"],
            ["Variance of the market factor return and covariances with the market factor return",
             "0.00109", "0.00053", "0.00022", "-0.00025"],
            ["Portfolio's monthly standard deviation of returns", "", "", "", "3.74%"],
        ]),
    ]
    expected_pages = set(PAGES)
    recorded = {item["page"] for item in tables + regions
                if item["file_contains"] == PATHWAY} | {45}
    assert recorded == expected_pages, (sorted(recorded), sorted(expected_pages))
    output = {
        "purpose": "Independent line-by-line visual comparison of PZ Equity scanned tables",
        "reviewed_pages": [
            {"file_contains": PATHWAY, "pages": PAGES},
            {"file_contains": CORE, "pages": [11]},
        ],
        "tables": tables,
        "regions": regions,
        "false_positives": [{
            "file_contains": PATHWAY, "page": 45, "table_index": 1,
            "reason": "Source is a plotted active-risk/active-return chart, not a text table; retain a cropped figure."
        }],
        "notes": [
            "Equity-Pathway p5 Fund A debt-to-equity ratio is 40%, not OCR 10%.",
            "Equity-Pathway p16 upper attribution table OCR omitted the entire Consumer staples row.",
            "Equity-Pathway p44 factor table OCR omitted the 3.74% portfolio standard-deviation row.",
            "Equity-Pathway p45 is a genuine plotted chart; figure crop handed to PZ builder owner.",
        ],
    }
    OUTPUT.write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n",
                      encoding="utf-8")
    print(f"{sum(len(item['pages']) for item in output['reviewed_pages'])} pages, "
          f"{len(tables)} table overrides, {len(regions)} region overrides, "
          f"{sum(len(item['rows']) for item in tables + regions)} verified rows")


if __name__ == "__main__":
    main()
