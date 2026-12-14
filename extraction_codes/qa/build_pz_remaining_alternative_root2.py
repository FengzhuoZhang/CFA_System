"""Source-checked two-column PZ Alternative-Core teaching tables.

Rows were transcribed line by line from source PDF pages 12, 15, and 19.
The bounded regions leave the questions below the tables in OCR order.
"""

from __future__ import annotations

import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
OUTPUT = HERE / "pz_remaining_alternative_root2.json"


def region(page: int, top: float, bottom: float, rows: list[list[str]]) -> dict:
    return {"file_contains": "Alternative-Core", "page": page,
            "top_y": top, "bottom_y": bottom, "rows": rows}


def main() -> None:
    regions = [
        region(12, .87, .602, [
            ["Investment considerations", "Investment Considerations Of Alternative Investments"],
            ["Properly Defining Risk Characteristics", "• Standard deviation is a poor representation of the risk characteristics of alternatives."],
            ["", "◦ Assets is illiquidity, valuations is subjective, and returns are not normally distributed."],
            ["", "• It could take years for capital to be invested and returned to the investor."],
            ["", "• Short only strategy: Capped on its upside but has unlimited downside risk."],
            ["", "• Option payouts: Limited downside but unlimited upside if executed properly"],
            ["Expected Return", "• “Building blocks” approach"],
            ["Selection of the appropriate investment vehicle", "• Direct investment in a private limited partnership structure"],
            ["", "◦ Appropriate for investor with the necessary scale and expertise."],
            ["", "• Funds of funds (FOFs):"],
            ["", "◦ Appropriate for investor lack scale and expertise"],
            ["", "◦ Offer a diversified alternative investment program for investors"],
            ["", "◦ FOF simplifies the investor’s accounting and reporting"],
            ["", "◦ Additional fees"],
            ["", "• Separately managed accounts (SMAs)/funds of one:"],
            ["", "◦ Appropriate for large institutions and family offices"],
            ["", "◦ “fund of one”—a limited partnership with a single client, easier to implement"],
            ["", "◦ alignment of interests problem: investment of GP capital alongside that of the LPs"],
            ["", "• Mutual funds/UCITS/publicly traded funds:"],
        ]),
        region(12, .57, .312, [
            ["", "Investment Considerations Of Alternative Investments"],
            ["Operational illiquidity issues", "• Secondary market: Significant discount to the NAV, require GP to approve the transaction."],
            ["", "• Understanding a drawdown structure"],
            ["", "◦ bring uncertain liquidity profile to investor → opportunity costs for the investor."],
            ["", "• Liquidity Risks Associated with the Underlying Investments"],
            ["", "◦ Equity-oriented hedge funds:"],
            ["", "▪ Short positions may be notably less liquid than long positions"],
            ["", "◦ Side pocket: “Side-pocketed” securities are not subject to general liquidity terms."],
            ["", "▪ The redeeming investor’s pro rata share of the side pocket would remain in the fund and be distributed when manager liquidates these assets."],
            ["", "◦ Leverage: If a strategy is levered, lenders have a first claim on the assets."],
            ["", "◦ Event-driven hedge funds: Tend to have longer investment horizons."],
            ["", "▪ The underlying investments are generally liquid, but the nature of the strategy is such that returns are realized in “chunks.”"],
            ["", "◦ Relative value hedge funds"],
            ["", "▪ Many funds include provisions to restrict redemptions under certain scenarios."],
            ["Expense And Fee Considerations", "• Significant variation between the gross and net of fee returns"],
            ["", "◦ For call-down-type fund structures (PE funds): management fee is charged on committed capital, not invested capital."],
            ["", "• Additional cost: Includes legal, custodial, audit, administration, accounting fees, due diligence costs and any brokerage commissions paid, etc."],
        ]),
        region(15, .89, .66, [
            ["Suitability Considerations", "Suitability Considerations"],
            ["Investment Horizon", "• Some strategies have longer investment Horizon"],
            ["", "◦ Investors with less than a 15-year investment horizon should generally avoid investments in private real estate, private real assets, and private equity funds."],
            ["", "• Some strategies can be entered and exited in shorter time frames"],
            ["", "◦ HF strategies that focus on public equities or managed futures have shorter lock-ups"],
            ["", "◦ secondary market may be used to shorten the entry and exit phases of the process"],
            ["Expertise", "• The investor should understand the risks of each strategies"],
            ["", "• The investment philosophy of the asset owner must be consistent with the principles of alternative investments."],
            ["Governance", "• A robust investment governance framework is structured to meet the needs of the investor."],
            ["", "◦ The long-and short-term objectives of the investment program are clearly articulated."],
            ["", "◦ Decision rights and responsibilities are specified."],
            ["", "◦ A formal investment policy has been adopted."],
            ["", "◦ A reporting framework is in place to monitor the program’s progress."],
            ["Transparency", "• Reporting for alternative funds is often less transparent compared to traditional assets"],
        ]),
        region(19, .81, .63, [
            ["", "Primary Approaches Of Desired Allocation"],
            ["Monte Carlo Simulation", "• relax the assumption of normally distributed returns."],
            ["", "• Estimate behavior of factors or assets in low-volatility regimes and high-volatility regimes generating different means and covariances estimated under the different regimes."],
            ["", "• mixture of the two normal distributions to generate an skewed and fat-tailed distribution."],
            ["Portfolio Optimization", "• Mean-variance optimization would likely over-allocate to alternative"],
            ["", "◦ MVO with Constraints & Mean-CVaR Optimization"],
            ["Risk Factor-Based Optimization", "• Investors may choose to optimize allocations to risk factors rather than asset classes."],
            ["", "• Separating fundamentally similar investments into distinct asset classes ignores the probability that both are exposed to the same risk factors."],
            ["", "• Some caveats with respect to risk factor-based allocations are that"],
            ["", "◦ Investors may hold different definitions for a given risk factor"],
            ["", "◦ Correlations among risk factors may shift under changing market conditions"],
            ["", "◦ Some factor sensitivities are very unstable"],
        ]),
    ]
    data = {
        "purpose": "Line-by-line visual review of previously missed two-column Alternative-Core tables",
        "reviewed_pages": [{"file_contains": "Alternative-Core", "pages": [12, 15, 19]}],
        "tables": [], "regions": regions, "false_positives": [],
    }
    OUTPUT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n",
                      encoding="utf-8")
    print(f"{OUTPUT.name}: {len(regions)} regions, "
          f"{sum(len(item['rows']) for item in regions)} source rows")


if __name__ == "__main__":
    main()
