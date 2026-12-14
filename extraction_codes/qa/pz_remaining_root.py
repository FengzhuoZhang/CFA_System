"""Line-by-line source transcriptions from the remaining PZ table audit.

Run from the repository root to write pz_remaining_root.json. The JPEG crops
used for review are temporary and are reproduced by render_pz_remaining_crops.
"""

from __future__ import annotations

import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
TABLES: dict[tuple[str, int, int], list[list[str]]] = {}
REGIONS: list[dict] = []
FALSE_POSITIVES: list[dict] = []
REVIEWED: dict[str, list[int]] = {
    "Asset allocation": [3, 4, 7, 9, 12, 15, 18, 19, 20, 25, 26, 28, 29, 30, 32, 33,
                         34, 37, 38, 41, 43, 45, 46, 47, 48, 50, 52,
                         56, 57, 58, 59, 61],
    "Alternative-Core": [7, 9, 10, 11, 13, 16],
    "CME-Core": [8, 9, 20, 23, 30, 33, 34, 36, 37],
    "Performance-Core": [3, 6, 7, 8, 10, 11, 17, 20],
}


def table(file: str, page: int, index: int, rows: list[list[str]]) -> None:
    width = len(rows[0])
    assert all(len(row) == width for row in rows), (file, page, index)
    TABLES[file, page, index] = rows


def region(file: str, page: int, top: float, bottom: float,
           rows: list[list[str]]) -> None:
    width = len(rows[0])
    assert all(len(row) == width for row in rows), (file, page)
    REGIONS.append({"file_contains": file, "page": page,
                    "top_y": top, "bottom_y": bottom, "rows": rows})


# Source page 3 has one long economic balance sheet. OCR divided it into two
# table blocks and lost several middle rows; replace the whole visual table.
region("Asset allocation", 3, .75, .42, [
    ["Assets", "", "Liabilities and Net Worth", ""],
    ["Financial Assets", "", "Financial Liabilities", ""],
    ["Investment portfolio", "8.00", "Mortgage: vacation property", "1.00"],
    ["Restricted shares", "1.00", "", ""],
    ["Real estate: residence", "2.00", "Extended Liabilities", ""],
    ["Real estate: vacation property", "3.00", "Everett's education", "1.50"],
    ["Defined contribution pension plan", "2.50", "Trust for Marshall", "2.00"],
    ["", "", "University endowment", "1.75"],
    ["", "", "PV of future consumption", "9.00"],
    ["Extended Assets", "", "Total Liabilities", "15.25"],
    ["Human capital", "4.50", "Net Worth", ""],
    ["", "", "Economic net worth", "5.75"],
    ["Total Assets", "21.00", "Total Liabilities and Net Worth", "21.00"],
])

table("Asset allocation", 4, 1, [
    ["Assets", "", "Liabilities and Net Worth", ""],
    ["Financial Assets", "", "Financial Liabilities", ""],
    ["Fixed income", "450,000", "Mortgage debt", "225,000"],
    ["Real estate", "400,000", "", ""],
    ["Equity", "800,000", "", ""],
    ["Extended Assets", "", "Extended Liabilities", ""],
    ["Human capital", "1,025,000", "Children's education", "275,000"],
    ["", "", "Endowment funding", "500,000"],
    ["", "", "Present value of consumption", "750,000"],
    ["Total Economic Assets", "2,675,000", "Total Economic Liabilities", "1,750,000"],
    ["", "", "Economic Net Worth", "925,000"],
])

table("Asset allocation", 7, 1, [
    ["", "Cash", "Fixed Income", "Global Equities", "Diversifying Strategies*"],
    ["Portfolio 1", "35%", "55%", "10%", "0%"],
    ["Portfolio 2", "10%", "15%", "65%", "10%"],
    ["Portfolio 3", "10%", "30%", "40%", "20%"],
])

table("Asset allocation", 9, 1, [
    ["Asset Class", "Allocation 1", "Allocation 2", "Allocation 3"],
    ["Equity", "10%", "25%", "50%"],
    ["Fixed income", "75%", "50%", "30%"],
    ["Real estate", "5%", "10%", "0%"],
    ["Private equity", "5%", "10%", "0%"],
    ["Cash", "5%", "5%", "20%"],
    ["Total", "100%", "100%", "100%"],
])

region("Asset allocation", 12, .88, .64, [
    ["Asset Allocation Approach", "Relation to Economic Balance Sheet", "Typical Objective", "Typical Uses and Asset Owner Types", "Relevant Risk Concepts"],
    ["Asset-only", "Does not explicitly model liabilities or goals", "Maximize Sharpe ratio for acceptable level of volatility", "Liabilities or goals not defined and/or simplicity is important; some foundations and endowments; sovereign wealth funds; individual investors", "Volatility of the portfolio's return (standard deviation) as a primary measure of risk; incorporate other risk sensitivities, such as tracking risk and downside risk"],
    ["Liability-relative", "Models legal and quasi-liabilities", "Fund liabilities and invest excess assets for growth", "Penalty for not meeting liabilities high; banks; defined benefit pensions; insurers", "Shortfall risk"],
    ["Goals-based", "Models goals", "Achieve goals with specified required probabilities of success", "Individual investors", "Risk of failing to achieve goals, e.g., the maximum acceptable probability of not achieving a goal"],
])

table("Asset allocation", 15, 1, [
    ["Asset Class", "Sharpe Ratio", "Correlation with Current Portfolio"],
    ["Global real estate (REITs)", "1.40", "0.70"],
    ["Emerging markets equities", "1.75", "0.70"],
    ["Global high-yield corporate bonds", "0.75", "0.55"],
])

region("Asset allocation", 18, .84, .62, [
    ["", "Strategic Allocation Target", "Fixed Width Ranges (+/-5%)", "Proportional Ranges (+/-1,000 bps)", "Cost-Benefit Analysis"],
    ["Domestic equity", "45%", "40%–50%", "40.5%–49.5%", "42%–48%"],
    ["International equity", "20%", "15%–25%", "18%–22%", "17%–23%"],
    ["Emerging markets equity", "5%", "0%–10%", "4.5%–5.5%", "4%–6%"],
    ["Fixed income", "30%", "25%–35%", "27%–33%", "28%–32%"],
    ["Total", "100%", "", "", ""],
])

region("Asset allocation", 19, .84, .61, [
    ["Factors", "Effect on corridor width", "Explanation"],
    ["Factors positively related to optimal corridor width", "", ""],
    ["Transaction costs", "The higher the transaction costs, the wider the optimal corridor", "High transaction costs set a high hurdle rate for rebalancing benefits to overcome."],
    ["Tax rates on CG", "The higher tax rates should also be associated with wider corridors", "For taxable investors, transactions trigger capital gains in jurisdictions that tax them"],
    ["Risk tolerance", "The higher the risk tolerance, the wider the optimal corridor", "High risk tolerance means less sensitivity to divergences from the target allocation"],
    ["Correlation with rest of portfolio", "The higher the correlation, the wider the optimal corridor", "When asset classes move in sync, further divergence from target weights is less likely"],
    ["Factors negatively related to optimal corridor width", "", ""],
    ["Asset class volatility", "The higher the asset class volatility, the narrower the optimal corridor", "High volatility relative to the rest means more likelihood to diverge from original allocation"],
    ["Volatility of rest of portfolio", "The higher the volatility of rest of portfolio, the narrower the optimal corridor", "High volatility of the rest means more likelihood to diverge from original allocation"],
    ["Liquidity", "Illiquid: wider rebalancing ranges", "Rebalancing of an illiquid asset may be rebalanced indirectly"],
    ["Beliefs in momentum", "Favor wider rebalancing ranges", "Mean reversion encourages tighter ranges"],
])

table("Asset allocation", 20, 1, [
    ["Asset Classes", "Asset Allocation", "Investable Global Market Weights"],
    ["Cash", "0", "—"],
    ["US bonds", "30", "17"],
    ["US TIPS", "0", "3"],
    ["Non-US bonds", "0", "22"],
    ["Emerging market equity", "25", "5"],
    ["Non-US developed equity", "20", "29"],
    ["US small- and mid-cap equity", "25", "4"],
    ["US large-cap equity", "0", "20"],
])
table("Asset allocation", 20, 2, [
    ["Asset Allocation", "Expected Return (%)", "Standard Deviation of Returns (%)"],
    ["A", "10", "12.0"],
    ["B", "8", "8.0"],
    ["C", "6", "2.0"],
])

table("Asset allocation", 25, 1, [
    ["Portfolio", "Expected Return", "Expected Standard Deviation of Return"],
    ["A", "8%", "14%"],
    ["B", "6%", "10%"],
])
table("Asset allocation", 26, 1, [
    ["", "Return", "Standard Deviation"],
    ["Portfolio 1", "10.50%", "20.0%"],
    ["Portfolio 2", "9.00", "13.0"],
    ["Portfolio 3", "7.75", "10.0"],
])

table("Asset allocation", 28, 1, [
    ["Asset Class", "Market Cap (trillions)", "Beta", "Expected returns", "MVO Asset Allocation"],
    ["Cash", "$4.2", "0.0", "2.0%", "10%"],
    ["US bonds", "$26.8", "0.5", "4.5%", "20%"],
    ["US equities", "$22.2", "1.4", "8.6%", "35%"],
    ["Global equities", "$27.5", "1.7", "10.5%", "20%"],
    ["Global bonds", "$27.1", "0.6", "4.7%", "15%"],
    ["Total", "$107.8", "", "", ""],
])
table("Asset allocation", 29, 1, [
    ["Asset Class", "Market Cap (trillions)", "Reverse Optimization", "MVO Approach", "Difference"],
    ["Cash", "$4.2", "3.9%", "10%", "-6.1%"],
    ["US bonds", "$26.8", "24.9%", "20%", "4.9%"],
    ["US equities", "$22.2", "20.6%", "35%", "-14.4%"],
    ["Global equities", "$27.5", "25.5%", "20%", "5.5%"],
    ["Global bonds", "$27.1", "25.1%", "15%", "10.1%"],
    ["Total", "$107.8", "100.0%", "100.0%", ""],
])

region("Asset allocation", 30, .39, .235, [
    ["Portfolio", "Expected Return", "Standard Deviation of Return", "Utility 1 (λ = -2)",
     "Utility 2 (λ = +2)", "Utility 3 (λ = +6)"],
    ["A", "10.0%", "20.0%", "14.00%", "6.00%", "-2.00%"],
    ["B", "8.0%", "12.0%", "9.44%", "6.56%", "3.68%"],
    ["C", "5.0%", "3.0%", "5.09%", "4.91%", "4.73%"],
])

table("Asset allocation", 32, 1, [
    ["Portfolio Number", "Expected Nominal Returns", "Standard Deviation", "Sharpe Ratio"],
    ["1", "4.2", "5.5%", "0.491"],
    ["2", "6", "7.4%", "0.608"],
    ["3", "6.5", "8.3%", "0.602"],
])
table("Asset allocation", 33, 1, [
    ["Portfolio Number", "Expected Nominal Returns", "Standard Deviation", "Sharpe Ratio"],
    ["1", "3%", "2.50%", "0.4"],
    ["2", "4%", "4.44%", "0.45"],
    ["3", "5%", "6%", "0.5"],
    ["4", "6%", "6.15%", "0.65"],
    ["5", "7%", "8.33%", "0.6"],
    ["6", "8%", "10.90%", "0.55"],
])

table("Asset allocation", 34, 1, [
    ["Mean-variance optimization", "Maximize the expected return of the portfolio for an expected level of risk. Inputs: returns, risks (standard deviations), and pair-wise correlations."],
    ["Objective function", "Maximize U_p = E(R_p) - 0.005 λσ_p². The risk aversion coefficient (λ) characterizes the investor's risk-return trade-off. Maximize SFR: [E(R_p)-R_f]/σ_p."],
    ["Constraint", "Budget or unity constraint: weights sum to 1. Positive weights only lead to corner portfolios."],
    ["Time Horizon", "Single-period framework."],
    ["Cash and Cash Equivalents", "Separating cash equivalents as a risk-free asset gives combinations of the risk-free asset with the tangency portfolio (highest Sharpe ratio); cash can also be included in the optimization."],
    ["Economic B/S", "Take extended assets and liabilities into asset allocation decisions."],
    ["Criticisms", "Outputs are highly sensitive to small changes in inputs; allocations may be highly concentrated; investors may care about more than mean and variance; sources of risk may not be diversified; allocations are not directly connected to liability value; MVO is a single-period framework."],
])
table("Asset allocation", 37, 1, [
    ["Asset class", "w", "E(R)", "MCTR"],
    ["Global Equities", "60%", "10%", "12.90%"],
    ["Fixed Income", "30%", "6%", "6.45%"],
    ["Real estate", "10%", "16%", "22.58%"],
])
table("Asset allocation", 38, 1, [
    ["Asset class", "w", "E(R)", "Excess Return", "MCTR", "Excess Return/MCTR"],
    ["Global Equities", "60%", "10%", "8%", "12.90%", "0.62"],
    ["Fixed Income", "30%", "6%", "4%", "6.45%", "0.62"],
    ["Real estate", "10%", "16%", "14%", "22.58%", "0.62"],
])
table("Asset allocation", 38, 2, [
    ["Asset Class", "Weight", "Beta"],
    ["Domestic equity", "30.4%", "1.09"],
    ["International equity", "24.4%", "1.05"],
    ["Domestic fixed income", "20.0%", "0.98"],
    ["International fixed income", "15.0%", "0.39"],
    ["Real assets", "10.0%", "1.60"],
    ["Cash", "0.2%", "0.00"],
    ["Total", "100.0%", "4"],
])
table("Asset allocation", 41, 1, [
    ["Asset Class", "Allocation 1", "Allocation 2", "Allocation 3"],
    ["Cash", "30%", "0%", "5%"],
    ["Index-linked government bonds", "50%", "80%", "10%"],
    ["Corporate bonds", "10%", "5%", "25%"],
    ["Equities", "10%", "15%", "60%"],
    ["Portfolio Statistics", "", "", ""],
    ["Expected return", "3.5%", "3.9%", "6.4%"],
    ["Expected standard deviation", "6.8%", "7.9%", "12.1%"],
])
table("Asset allocation", 43, 1, [
    ["Expected Return", "13%", "12%", "11%"],
    ["Standard deviation of return", "24%", "18%", "19%"],
    ["Macaulay duration", "3.75", "3.06", "2.86"],
    ["Convexity", "", "", ""],
])

table("Asset allocation", 45, 1, [
    ["Expected return, in percent", "4.60", "5.80", "7.00", "8.20", "9.40"],
    ["Expected volatility, in percent", "3.46", "5.51", "8.08", "10.80", "13.59"],
    ["Required Success Rate / Minimum Expected Return", "", "", "", "", ""],
    ["99%", "1.00", "0.07", "-1.40", "-3.04", "-4.74"],
    ["95%", "2.05", "1.75", "1.06", "0.25", "-0.60"],
    ["90%", "2.62", "2.64", "2.37", "2.01", "1.61"],
    ["85%", "3.00", "3.25", "3.26", "3.19", "3.10"],
    ["75%", "3.56", "4.14", "4.56", "4.94", "5.30"],
])
region("Asset allocation", 45, .25, .10, [
    ["", "Module A", "Module B", "Module C"],
    ["Expected return", "6.1%", "7.5%", "8.3%"],
    ["Expected volatility", "5.9%", "7.9%", "10.1%"],
    ["Annualized Minimum Expectation Returns", "", "", ""],
    ["Time Horizon (years)", "10", "", ""],
    ["Required Success 85%", "4.2%", "5.0%", "4.9%"],
    ["Required Success 75%", "4.8%", "5.8%", "6.1%"],
])
table("Asset allocation", 46, 1, [
    ["Time Horizon (years)", "25", "", ""],
    ["Required Success 85%", "4.9%", "5.9%", "6.2%"],
    ["Required Success 75%", "5.3%", "6.4%", "6.9%"],
])
table("Asset allocation", 46, 2, [
    ["Module A", "Module B", "Module C"],
    ["25.7%", "46.0%", "28.3%"],
])
region("Asset allocation", 46, .67, .50, [
    ["", "Goal 1", "Goal 2", "Surplus"],
    ["Horizon (years)", "10", "25", "N/A"],
    ["Prob. of success", "85%", "75%", "N/A"],
    ["Selected module", "B", "C", "A"],
    ["Discount rate", "5.0%", "6.9%", "N/A"],
    ["Dollars invested (USD millions)", "USD 4.60", "USD 2.83", "USD 2.57"],
    ["As a % of total", "46.0%", "28.3%", "25.7%"],
])
table("Asset allocation", 47, 1, [
    ["Sub-Portfolio", "BY", "CZ"],
    ["Expected return (%)", "5.70", "7.10"],
    ["Expected volatility (%)", "5.10", "7.40"],
    ["Current portfolio allocations (%)", "40", "60"],
])
region("Asset allocation", 47, .565, .40, [
    ["Probability (%)", "BY: Minimum Expected Return (%)", "CZ: Minimum Expected Return (%)"],
    ["Time horizon: 10 years", "", ""],
    ["99", "2.90", "2.50"],
    ["90", "3.40", "2.80"],
    ["85", "3.60", "3.00"],
    ["Time horizon: 20 years", "", ""],
    ["95", "5.10", "5.40"],
    ["90", "5.20", "5.70"],
    ["85", "5.60", "5.90"],
])
table("Asset allocation", 48, 1, [
    ["Portfolio Characteristics", "A", "B", "C", "D"],
    ["Expected return", "6.5%", "7.9%", "8.5%", "8.8%"],
    ["Expected volatility", "6.0%", "7.7%", "8.8%", "9.7%"],
    ["Annualized Minimum Expectation Returns", "", "", "", ""],
    ["Time Horizon", "5 Years", "", "", ""],
    ["Required Success", "", "", "", ""],
])
table("Asset allocation", 50, 1, [
    ["Goals", "1", "2", "3", "Surplus"],
    ["Horizon (years)", "5", "10", "25", ""],
    ["Probability of success", "85%", "99%", "75%", ""],
    ["Selected module", "C", "B", "D", "A"],
    ["Discount rate", "4.4%", "2.2%", "7.5%", ""],
    ["Dollars invested (millions)", "$4.03", "$1.01", "$1.64", "$1.32"],
    ["As a % of total", "50.4%", "12.7%", "20.5%", "16.4%"],
])
# The source formula on page 50 is editable text; it is not a data table.
FALSE_POSITIVES.append({"file_contains": "Asset allocation", "page": 50,
                        "table_index": 2, "reason": "Present-value equation, not a table"})
region("Asset allocation", 52, .86, .69, [
    ["Total Financial Assets", "", "", "", "", "", "25,000"],
    ["Goals", "1", "2", "3", "4", "Surplus", "Overall Asset Allocation"],
    ["Horizon (years)", "5", "25", "10", "20", "", ""],
    ["Required probability of success", "95%", "85%", "90%", "75%", "", ""],
    ["Discount rate", "2.3%", "6.1%", "4.1%", "6.8%", "", ""],
    ["Overall expected return E(R_t)", "", "", "", "", "", "7.1%"],
    ["Overall volatility σ(R_t)", "", "", "", "", "", "7.6%"],
    ["Module", "A", "F", "D", "F", "C", ""],
    ["Required capital in currency", "2,430", "4,978", "6,671", "2,679", "8,242", "25,000"],
    ["Required capital as % of total", "9.7%", "19.9%", "26.7%", "10.7%", "33.0%", "100.0%"],
])
table("Asset allocation", 56, 1, [
    ["Account", "Alternative", "Justify each selection"],
    ["$5.5 Million Account", "Alternative 1 or 2", ""],
    ["$3.0 Million Account", "Alternative 1 or 2", ""],
])
table("Asset allocation", 57, 1, [
    ["Account", "Alternative", "Justify each selection"],
    ["$3.0 Million Account", "Alternative 1", "The $3.0 million is a tax-deferred retirement account. Pre-tax volatility is higher than after-tax volatility, so the rebalancing range for a pre-tax account is narrower. Alternative 1 has an 8.0% range, compared with Alternative 2's 10.7% range, for the same risk constraint."],
])
table("Asset allocation", 58, 1, [
    ["Fund Name", "Existing Allocation", "Proposed Allocation", "Fund Size in Billions (AUM)", "Fund Minimum Investment"],
    ["Global Equity Fund", "70%", "70%", "$25", "$500,000"],
    ["Investment-Grade Bond Fund", "27%", "17%", "$50", "$250,000"],
    ["Sun-Fin Private Equity Fund", "0%", "10%", "$0.40", "$1,000,000"],
])
table("Asset allocation", 59, 1, [
    ["Fund Name", "Existing Allocation", "Proposed Allocation", "Fund Size in Billions (AUM)", "Fund Minimum Investment"],
    ["Large-Cap Equity Fund", "49%", "29%", "$50", "$250,000"],
    ["Investment-Grade Bond Fund", "49%", "59%", "$80", "$500,000"],
    ["CFQ Private Equity Fund", "0%", "10%", "$0.50", "$5,000,000"],
    ["Cash Equivalent Fund", "2%", "2%", "$50", "$250,000"],
])
table("Asset allocation", 61, 1, [
    ["Revising the Strategic Asset Allocation", "Trigger a special review of the asset allocation policy"],
    ["Change in goals", "Changes in business conditions; a change in the investor's personal circumstances"],
    ["Change in constraints", "Changes in expected payments from the fund; a significant cash inflow or unanticipated expenditure; changes in regulations, time horizon and asset size"],
    ["Change in beliefs", "Changes in the economic environment and capital market expectations; a change in trustees or committee members"],
    ["Short-term Shifts in Asset Allocation (TAA) — Evaluation", "Performance of TAA relative to SAA: Sharpe ratio; information ratio or t-statistic; plotting the realized return and risk"],
    ["TAA — Disadvantages", "Additional costs from higher trading costs and taxes; increased concentration of risk"],
    ["TAA — Two broad approaches", "Discretionary TAA uses qualitative interpretation; systematic TAA uses quantitative signals"],
])

table("Alternative-Core", 7, 2, [
    ["Alternative investment", "Role"],
    ["PE", "Return enhancer; the return comes from compensation for illiquidity risk; limited diversification benefits to an equity portfolio; private equity volatility is not directly observable"],
    ["Hedge Funds", "Risk reducers and return enhancers"],
    ["Real Assets", "Hedge against inflation: commodities and energy, timber and farmland, infrastructure"],
    ["Commercial Real Estate", "Hedge unanticipated inflation: increase rents; value of buildings may increase with inflation. Core: fully occupied properties and collecting rents (income oriented). Opportunistic: ground-up property or distressed assets (capital appreciation)"],
    ["Private credit", "Distressed investment (equity-like profile) and direct lending (income-producing assets)"],
])
table("Alternative-Core", 9, 1, [
    ["Traditional Approach", "Category", "Equity & Equity-like", "Fixed Income", "Real estate"],
    ["Liquidity-based", "Marketable / Liquid", "Public Equity; LS Equity, HF", "Fixed income; Cash", "Public Real Estate; Commodities"],
    ["Liquidity-based", "Private / Illiquid", "Private Equity", "Private Credit", "Private Real Estate; Private Real Assets"],
])
table("Alternative-Core", 9, 3, [
    ["Economic Growth", "Deflation", "Moderate Inflation", "High Inflation"],
    ["High Economic Growth", "", "Public & Private Equity; High-yield Bonds and Private Credit", "Real estate, Commodities"],
    ["Low Economic growth / recession", "Government bonds", "", "Inflation-Linked Bonds, Gold"],
])
region("Alternative-Core", 10, .87, .68, [
    ["Approach", "Strengths", "Limitations"],
    ["Traditional approaches", "Easy to communicate; relevance for liquidity management and operational considerations", "Over-estimation of portfolio diversification; obscured primary drivers of risk"],
    ["Risk-based approaches", "Common risk factor identification; integrated risk framework", "Sensitivity to the historical look-back period; implementation hurdles; determining which risk factors should be used and how to measure them in different asset classes"],
])
table("Alternative-Core", 11, 1, [
    ["Asset Class", "Public Equities", "Broad Fixed Income", "Private Equities", "Hedge Funds", "Public Real Estate", "Total"],
    ["Target", "45%", "25%", "10%", "10%", "10%", "100%"],
    ["Range", "35%–55%", "15%–35%", "0%–12%", "0%–12%", "0%–12%", "–"],
])
table("Alternative-Core", 13, 1, [
    ["Investment Considerations of Alternative Investments", ""],
    ["Tax Considerations", "Tax inefficient strategy: generates substantial short-term gains or taxable income and can significantly erode anticipated return benefits. Tax-exempt investors may be insensitive to tax efficiency."],
    ["Other Considerations", "Smaller investors may build a diversified investment with an intermediary (fund of funds); large investors can build a program in-house. Can the investor identify and access top-tier managers, who are often capacity constrained? Can the investor conduct effective due diligence? What skills and resources are available in-house to evaluate and monitor an alternative investment program?"],
])
table("Alternative-Core", 13, 2, [
    ["Asset Class", "Public Equities", "Broad Fixed Income", "Private Equities", "Hedge Funds", "Public Real Estate", "Total"],
    ["Target", "45%", "25%", "10%", "10%", "10%", "100%"],
    ["Range", "35%–55%", "15%–35%", "0%–12%", "0%–12%", "0%–12%", "–"],
])
table("Alternative-Core", 16, 1, [
    ["Alternative Portfolio", "Cash", "Public Equity", "Gov't.", "Credit", "Hedge Fund", "Real Estate", "Private Equity"],
    ["A", "4.0%", "35.0%", "6.0%", "5.0%", "20.0%", "10.0%", "20.0%"],
    ["B", "2.0%", "40.0%", "8.0%", "3.0%", "15.0%", "7.0%", "25.0%"],
    ["C", "1.0%", "50.0%", "3.0%", "6.0%", "10.0%", "0.0%", "30.0%"],
])
table("Alternative-Core", 16, 2, [
    ["Alternative Portfolio", "1-Year 99% VaR", "1-Year 99% CVaR", "Probability of Meeting 6% Real Return (10-Year Horizon)", "Probability of Purchasing Power Impairment (10-Year Horizon)"],
    ["A", "−16.3%", "−19.4%", "56.1%", "2.5%"],
    ["B", "−17.4%", "−20.6%", "58.8%", "2.8%"],
    ["C", "−19.3%", "−22.7%", "61.0%", "4.0%"],
])

table("CME-Core", 8, 1, [
    ["U.S. Macroeconomic Data", "Value", "U.S. Macroeconomic Data", "Value"],
    ["Growth in real consumer spending", "3.1%", "Yield on 10-yr. U.S. Treasury bonds", "2.7%"],
    ["Growth in potential labor force", "1.9%", "Growth in real investment spending", "3.1%"],
    ["Growth in labor force participation", "-0.3%", "Growth in total factor productivity", "0.5%"],
    ["Growth in labor productivity", "1.4%", "Change in trade deficit", "-0.5%"],
])
table("CME-Core", 8, 2, [
    ["Growth from changes in:", "", "(%)"],
    ["Employment", "Growth in potential labor force", "+1.9"],
    ["", "Growth in labor force participation", "-0.3"],
    ["+ Labor productivity", "Growth in labor productivity", "+1.4"],
    ["= Estimate of GDP growth rate", "", "=3.0"],
])
# The answer comparison begins on page 9 and continues on page 10.
table("CME-Core", 9, 1, [
    ["", "Cambo's Forecasting Approach", "Chief Economist's Forecasting Approach"],
    ["Strengths", "The leading indicator-based approach is simple since it requires following a limited number of economic/financial variables.", "Econometric models can be quite robust and can examine impact of many potential variables. New data may be collected and consistently used within models to quickly generate output."],
])
table("CME-Core", 20, 1, [
    ["Input", "Value"],
    ["Risk-free interest rate (1-year, incorporating 0.6% inflation expectation)", "1.0%"],
    ["Term premium (10-year vs. 1-year government bond)", "1%"],
    ["10-year BBB credit premium (over 10-year government bond)", "75bp"],
    ["Estimated liquidity premium on 10-year corporate bonds", "55bp"],
])
table("CME-Core", 20, 2, [
    ["Security", "Risk free interest rate (nominal) (%)", "+", "Premiums (%)", "=", "Expected annual fixed-income return (%)"],
    ["1-year government bond", "1", "+", "0", "=", "1"],
    ["10-year government bond", "1", "+", "1", "=", "2"],
])
table("CME-Core", 23, 1, [
    ["Factor", "Emerging Republic A", "Emerging Republic B"],
    ["Fiscal deficit/GDP", "6.50%", "8.20%"],
    ["Debt/GDP", "90.10%", "104.20%"],
    ["Current account deficit", "5.20% of GDP", "7.10% of GDP"],
    ["Foreign exchange reserves", "90.30% of short-term debt", "70.10% of short-term debt"],
])
region("CME-Core", 30, .46, .28, [
    ["Observation", "Country X", "Country Y"],
    ["Expected inflation over next year", "2.0%", "3.0%"],
    ["Short-term (1-month) government rate", "Decrease", "Increase"],
    ["Expected (forward-looking) GDP growth over next year", "2.0%", "3.3%"],
    ["New national laws enable foreign direct investment in real estate/financial companies", "Yes", "No"],
    ["Current account surplus (deficit)", "8%", "−1%"],
])
region("CME-Core", 30, .24, .10, [
    ["Observation", "Country X", "Country Y"],
    ["Expected inflation over next year", "2.0%", "3.0%"],
    ["Short-term (1-month) government rate", "Decrease", "Increase"],
    ["Expected (forward-looking) GDP growth over next year", "2.0%", "3.3%"],
    ["New national laws enable foreign direct investment in real estate/financial companies", "Yes", "No"],
])
table("CME-Core", 33, 1, [
    ["Index", "Mean", "Variance", ""],
    ["SCIRP", "5.40%", "0.2704", ""],
    ["CCIRP", "4.60%", "0.0784", ""],
    ["TELIRP", "2.80%", "0.1024", ""],
    ["Regression Coefficient", "a", "b (CCIRP)", "b (TELIRP)"],
    ["Coefficient value", "0.011", "1.02", "1.045"],
    ["Note", "CCIRP and TELIRP are uncorrelated.", "", ""],
])
table("CME-Core", 34, 1, [
    ["", "Global Equity", "Global Bonds"],
    ["Global Equity", "0.0225", "0.0022"],
    ["Global Bonds", "0.0022", "0.0025"],
])
table("CME-Core", 34, 2, [
    ["", "Global Equity Sensitivity", "Global Bonds Sensitivity", "Residual Risk"],
    ["Market 1", "1.20", "0.00", "12.00%"],
    ["Market 2", "0.90", "0.00", "7.00%"],
    ["Market 3", "0.00", "0.95", "1.80%"],
])
table("CME-Core", 36, 1, [
    ["Factor", "Emerging Republic A", "Emerging Republic B"],
    ["Fiscal deficit/GDP", "6.50%", "8.20%"],
    ["Debt/GDP", "90.10%", "104.20%"],
    ["Current account deficit", "5.20% of GDP", "7.10% of GDP"],
    ["Foreign exchange reserves", "90.30% of short-term debt", "70.10% of short-term debt"],
])
table("CME-Core", 37, 1, [
    ["Asset Class", "Minimum Weight", "Maximum Weight", "Actual Weight"],
    ["Fixed income—Domestic", "40.00%", "80.00%", "43.22%"],
    ["Fixed income—International", "5.00%", "10.00%", "6.17%"],
    ["Fixed income—Emerging markets", "0.00%", "2.00%", "0.00%"],
    ["Alternatives—Real estate", "2.00%", "6.00%", "3.34%"],
])

table("Performance-Core", 3, 1, [
    ["Attribution Approach", "Description", "Most Appropriate"],
    ["Returns-based", "Uses only total portfolio returns to identify components that have generated the returns", "When underlying portfolio holding information isn't available with sufficient frequency"],
    ["Holdings-based", "References the beginning-of-period holdings of the portfolio; calculated with daily, weekly, or monthly data", "For investment strategies with low turnover (e.g., passive strategies); extensive data with shorter time intervals"],
])
# Source table starts on page 5 and continues at the top of page 6. The OCR
# detected only its first three page-6 rows, so replace the entire page-6 band.
region("Performance-Core", 6, .96, .74, [
    ["Region", "Fund Weight", "Benchmark Weight", "Fund Return", "Benchmark Return"],
    ["North America", "10.84%", "7.67%", "16.50%", "16.47%"],
    ["Greater Europe", "38.92%", "42.35%", "23.16%", "25.43%"],
    ["Developed Asia and Australasia", "29.86%", "31.16%", "11.33%", "12.85%"],
    ["South America", "20.38%", "18.82%", "20.00%", "35.26%"],
    ["Total", "100%", "100%", "18.26%", "22.67%"],
])
region("Performance-Core", 7, .65, .43, [
    ["Return Attribution (Segment Level)", "Allocation", "Selection + Interaction", "Total"],
    ["North America", "−0.1966%", "0.0033%", "−0.1934%"],
    ["Greater Europe", "−0.0946%", "−0.8835%", "−0.9781%"],
    ["Developed Asia and Australasia", "0.1277%", "−0.4539%", "−0.3262%"],
    ["South America", "0.1964%", "−3.1100%", "−2.9136%"],
    ["Total", "0.0329%", "−4.4441%", "−4.4112%"],
])
region("Performance-Core", 8, .87, .62, [
    ["Country", "Fund Weight", "Benchmark Weight", "Fund Return", "Benchmark Return", "Allocation", "Selection", "Interaction"],
    ["France", "25.00%", "20.00%", "10.80%", "8.00%", "−0.20%", "0.56%", "0.14%"],
    ["Germany", "15.00%", "20.00%", "16.50%", "13.70%", "−0.09%", "0.56%", "−0.14%"],
    ["China", "35.00%", "25.00%", "8.40%", "6.00%", "−0.60%", "0.60%", "0.24%"],
    ["United States", "18.00%", "30.00%", "21.10%", "20.00%", "−0.96%", "0.33%", "−0.13%"],
    ["Japan", "7.00%", "5.00%", "1.30%", "3.20%", "?", "?", "?"],
    ["Total", "100%", "100%", "12.00%", "12.00%", "?", "?", "?"],
])
# Page 10 is a diagram composed entirely of text and formulas. Transcribe it
# as editable cells instead of retaining a screenshot.
region("Performance-Core", 10, .91, .64, [
    ["Return Attribution", "Method and relationship"],
    ["Micro (individual portfolio level): Equity Return Attribution", "The Brinson Model; Factor-Based Return Attribution"],
    ["Micro: Fixed-Income Return Attribution", "Exposure decomposition—duration based; yield curve decomposition—duration based or full repricing based"],
    ["Macro (fund sponsor level)", "Allocation, selection, and interaction"],
    ["The Brinson Model—Allocation effect", "A = Σ_i (w_i − W_i) B_i"],
    ["The Brinson Model—Security selection", "S = Σ_i W_i (R_i − B_i)"],
    ["The Brinson Model—Interaction effect", "I = Σ_i (w_i − W_i)(R_i − B_i)"],
    ["Factor-Based Return Attribution", "Carhart model: R_p − R_f = α_p + b_p1 RMRF + b_p2 SMB + b_p3 HML + b_p4 WML + E_p"],
    ["Macro Attribution—Allocation", "A = (w_i − W_i)(B_i − B)"],
    ["Macro Attribution—Selection", "S = W_i(R_i − B_i)"],
    ["Macro Attribution—Interaction", "I = (w_i − W_i)(R_i − B_i)"],
])
table("Performance-Core", 11, 1, [
    ["Investment Decision Making Process", "Relative (vs. Benchmark)", "Absolute"],
    ["Bottom up", "Position's marginal contribution to tracking risk", "Position's marginal contribution to total risk"],
    ["Top down", "Attribute tracking risk to relative allocation and selection decisions", "Factor's marginal contribution to total risk and specific risk"],
    ["Factor based", "Factor's marginal contribution to tracking risk and active specific risk", ""],
])
table("Performance-Core", 17, 1, [
    ["Manager", "Large-cap skill level", "Small-cap skill level"],
    ["1", "Skilled", "Unskilled"],
    ["2", "Skilled", "Skilled"],
    ["3", "Unskilled", "Unskilled"],
])
table("Performance-Core", 20, 1, [
    ["Investment Manager", "Upside Capture", "Downside Capture"],
    ["Oakfarm Investments", "75%", "75%"],
    ["Sailboat Asset Management", "90%", "125%"],
    ["TripleCircle Investors", "90%", "75%"],
])


def main() -> None:
    data = {
        "purpose": "Visual comparison of PZ dense tables, cell by cell, with the scanned source PDFs",
        "reviewed_pages": [{"file_contains": name, "pages": sorted(set(pages))}
                           for name, pages in REVIEWED.items()],
        "tables": [{"file_contains": file, "page": page, "table_index": index,
                    "rows": rows}
                   for (file, page, index), rows in sorted(TABLES.items())],
        "regions": REGIONS,
        "false_positives": FALSE_POSITIVES,
    }
    dest = HERE / "pz_remaining_root.json"
    dest.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{len(data['tables'])} tables, {len(REGIONS)} full regions, "
          f"{sum(map(len, REVIEWED.values()))} reviewed pages -> {dest}")


if __name__ == "__main__":
    main()
