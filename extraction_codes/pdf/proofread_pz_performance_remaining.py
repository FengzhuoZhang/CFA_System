"""Verified PZ Performance table rows from six scanned source pages."""

from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "extraction_codes/qa/pz_remaining_performance_agent2.json"
FILE = "Performance-Core"
PAGES = [18, 21, 24, 27, 29, 30]


def table(page: int, table_index: int, rows: list[list[str]]) -> dict:
    assert rows and len({len(row) for row in rows}) == 1
    return {"file_contains": FILE, "page": page,
            "table_index": table_index, "rows": rows}


def region(page: int, top_y: float, bottom_y: float,
           rows: list[list[str]]) -> dict:
    assert 1 >= top_y > bottom_y >= 0
    assert rows and len({len(row) for row in rows}) == 1
    return {"file_contains": FILE, "page": page, "top_y": top_y,
            "bottom_y": bottom_y, "rows": rows}


def main() -> None:
    tables = [
        table(24, 2, [
            ["Fund", "2016 Gross Return (%)", "2016 Benchmark Return (%)",
             "2017 Gross Return (%)", "2017 Benchmark Return (%)",
             "2018 Gross Return (%)", "2018 Benchmark Return (%)"],
            ["Red Grass Fund", "8.00", "8.00", "-2.00", "-10.00", "5.00", "4.50"],
            ["Blue Water Fund", "10.00", "9.00", "-4.00", "-1.50", "14.00", "2.00"],
            ["Yellow Wood Fund", "15.00", "14.00", "-5.00", "-6.50", "7.00", "9.50"],
        ]),
        table(27, 1, [
            ["Investment Manager", "Base Fee", "Performance Fee Amount",
             "Applied to", "Applied on"],
            ["Oakfarm Investments", "65 bps", "10%", "Positive returns only",
             "Return net of base fee"],
            ["Sailboat Asset Management", "55 bps", "10%",
             "Positive returns only", "Excess return gross of base fee"],
            ["TripleCircle Investors", "70 bps", "1%",
             "Both positive and negative returns", "Return net of base fee"],
        ]),
        table(27, 2, [
            ["Scenario", "Portfolio Gross Return", "S&P 500 Index Return"],
            ["Year 1", "8%", "6%"],
            ["Year 2", "-7%", "-10%"],
        ]),
        table(29, 1, [
            ["Fee Type", "Hidden Lake", "Carpenter Management"],
            ["Base Fee", "0.30%", "0.18%*"],
            ["Sharing**", "15%", "20%"],
            ["Maximum Annual Fee", "N/A", "0.80%"],
            ["* Minimum fee.", "", ""],
            ["** On active return, beyond base fee.", "", ""],
        ]),
    ]
    regions = [
        region(18, 0.890, 0.645, [
            ["Manager Selection Process Overview", ""],
            ["Universe", "Defining the universe: Suitability; Style; Active vs. passive."],
            ["Quantitative Analysis", "Investment due diligence: Attribution and Appraisal; "
             "Capture ratio; Drawdown."],
            ["Qualitative Analysis: Investment due diligence",
             "Philosophy; Process; People; Portfolio."],
            ["Qualitative Analysis: Operational due diligence",
             "Process and procedure; Firm, Terms; Investment vehicle; Monitoring."],
            ["Defining the Manager Universe",
             "The objective: reduce to a manageable size. Third-party categorization; "
             "Returns-based style analysis; Holdings-based style analysis; Manager experience."],
            ["Type I errors", "Hire/Retain below-expectations manager (no skill). "
             "Explicit costs (errors of commission), more transparent to investors."],
            ["Type II errors", "Do not hire / fire at-or-above-expectations manager (skill). "
             "Opportunity costs (errors of omission), less transparent to investors."],
            ["Correct decisions", "Hire/Retain skilled manager; do not hire / fire unskilled manager."],
            ["Qualitative considerations",
             "Worry more about Type I errors than Type II errors. Consistent Type II errors show "
             "weaknesses in manager selection. Efficient markets exhibit smaller differences "
             "between skilled and unskilled managers."],
        ]),
        region(21, 0.425, 0.195, [
            ["Quantitative Elements of Manager Search and Selection",
             "Returns-based style analysis", "Holdings-based style analysis"],
            ["Style Analysis: approach", "Top-down approach", "Bottom-up approach"],
            ["Advantages",
             "Straightforward; does not require a lot of data. Identifies drivers for "
             "complicated strategies. Not subject to window dressing. Can be estimated "
             "immediately after data become available.",
             "Estimates current risk factors. Comparable through time. Accurate view of "
             "risk exposures, subject to window dressing. Can be estimated immediately "
             "after data become available."],
            ["Disadvantages",
             "An imprecise tool. Stale prices for illiquid securities.",
             "High complexity, depending on timing and transparency provided by the manager. "
             "Accuracy may be compromised for high-turnover strategies. Difficult to estimate "
             "if the strategy is complex. Stale prices for illiquid securities."],
            ["Capture ratios",
             "Help assess manager suitability relative to the investor's IPS. Evaluate "
             "consistency between stated and reported investment performance.", ""],
            ["Drawdown",
             "Stress-tests the investment process when principal-agent conflicts may increase.", ""],
        ]),
        region(24, 0.840, 0.540, [
            ["Exhibit 1 Fee Schedules", "", "", "", ""],
            ["Fund", "Computed Fee", "Base Fee", "Sharing", "Maximum Annual Fee"],
            ["Red Grass Fund",
             "Higher of either (1) base or (2) base plus sharing of positive performance; "
             "sharing is based on return net of the base fee.",
             "1.00%", "20%", "na"],
            ["Blue Water Fund",
             "Higher of either (1) base or (2) base plus sharing of positive performance, "
             "up to a maximum annual fee of 2.50%; sharing is based on active return.",
             "0.50%", "20%", "2.50%"],
            ["Yellow Wood Fund",
             "Base plus sharing of both positive and negative performance; sharing is based "
             "on return net of the base fee.",
             "1.50%", "20%", "na"],
        ]),
        region(29, 0.265, 0.125, [
            ["Qualitative Elements: Investment due diligence", ""],
            ["Investment Philosophy",
             "The factors that drive performance and the manager's beliefs. Passive "
             "investment philosophy: markets are sufficiently efficient. Active investment "
             "philosophy: markets are sufficiently inefficient, including behavioral and "
             "structural inefficiencies."],
            ["Investment Personnel",
             "An investment process can only be as good as the people who create and "
             "implement it. Even the best process can be compromised by poor execution "
             "by the people involved."],
            ["Investment Decision-Making Process",
             "Signal Creation (Idea Generation): Unique, Timely, Interpreted differently. "
             "Signal Capture (Idea Implementation). Portfolio Construction. Monitoring "
             "the Portfolio."],
        ]),
        region(30, 0.910, 0.425, [
            ["Operational due diligence", ""],
            ["Firm", "It is critical that the firm's interests are aligned with those of the investor."],
            ["Investment Vehicle",
             "Pooled or commingled vehicle and separately managed account (SMA). "
             "Advantages of SMA vehicles: Ownership; Customization; Tax efficiency; "
             "Transparency. Additional due diligence of SMA vehicles: Cost; Tracking risk; "
             "Investor behavior."],
            ["Terms: Liquidity",
             "The most liquid vehicles are closed-end funds and ETFs. Advantage: Limited "
             "liquidity allows funds to take long-term views. Disadvantage: Limited liquidity "
             "reduces the investor's flexibility."],
            ["Terms: AUM fees (ad valorem fees)",
             "Fixed percentage rates to AUM. Managers benefit from rising portfolio values. "
             "Assets are typically 'sticky': once a manager's assets are large, he might not "
             "want to risk losing them. An incentive fee may be useful."],
            ["Terms: Performance-Based Fees",
             "Reward managers with a share of return. May include maximum and high-water "
             "mark (or clawback) features."],
            ["Symmetrical performance-based fee",
             "Computed fee = Base + Sharing of performance."],
            ["Bonus structure: downside not fully exposed, upside fully exposed",
             "Fee = Higher of either (1) Base or (2) Base plus sharing of positive performance."],
            ["Bonus structure: neither downside nor upside fully exposed",
             "Fee = Higher of (1) Base or (2) Base plus sharing of performance, to a limit."],
            ["Other considerations of Performance-Based Fees",
             "Work to align interests of managers and investors. Can create tensions: "
             "base fees when managers underperform. May lead to misestimates of portfolio "
             "risk: convert symmetrical gross active return distributions into asymmetrical "
             "net active return distributions, reducing variability on the upside but not "
             "the downside. Bonus-style fees are equivalent to a manager's call option "
             "on a share of active return."],
        ]),
    ]
    output = {
        "purpose": "Independent line-by-line visual comparison of six PZ Performance scanned pages",
        "reviewed_pages": [{"file_contains": FILE, "pages": PAGES}],
        "tables": tables,
        "regions": regions,
        "false_positives": [],
        "notes": [
            "Page 18 has an arrow-and-decision-matrix teaching graphic; its text is transcribed "
            "in an editable region, and the figure crop coordinates were given to the PZ builder owner.",
            "Page 24 fee schedule OCR omitted Blue Water and Yellow Wood fund rows.",
            "Pages 21, 29, and 30 contain text-only teaching tables; all visible content is "
            "represented as editable region rows, without screenshots.",
        ],
    }
    recorded = {item["page"] for item in tables + regions}
    assert recorded == set(PAGES), (recorded, set(PAGES))
    OUTPUT.write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n",
                      encoding="utf-8")
    print(f"{len(PAGES)} pages, {len(tables)} table overrides, "
          f"{len(regions)} region overrides, "
          f"{sum(len(item['rows']) for item in tables + regions)} verified rows")


if __name__ == "__main__":
    main()
