"""Record visual, row-by-row proofing of PZ Derivatives PDF table pages.

The rows below were transcribed against the rendered original PDF pages, not
inferred from the earlier OCR grid.  This is an independent QA input for
extract_pz_exams.py; it does not alter the source or generated PZ files.
"""

from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "extraction_codes/qa/pz_remaining_2026_agent.json"
PAGES = [2, 3, 4, 5, 7, 8, 9, 10, 11, 21, 22, 23, 25, 26, 27,
         31, 32, 33, 36, 37, 41, 43, 44, 48, 49, 50, 51]
FILE = "Derivatives"
tables: list[dict] = []
false_positives: list[dict] = []


def table(page: int, index: int, rows: list[list[str]], note: str = "") -> None:
    item = {"file_contains": FILE, "page": page, "table_index": index,
            "rows": rows}
    if note:
        item["note"] = note
    tables.append(item)


def false(page: int, index: int, reason: str) -> None:
    false_positives.append({"file_contains": FILE, "page": page,
                            "table_index": index, "reason": reason})


false(2, 1, "Table of contents, not a dense data exhibit")
false(2, 2, "Continuation of table of contents, not a dense data exhibit")

table(3, 1, [
    ["Maturity", "At Initiation", "Three Months Later", "At Maturity"],
    ["Spot (USD/EUR)", "1.3935/1.3983", "1.4106/1.4210", "1.4189/1.4289"],
    ["3-month forward", "−8.1/−7.6", "−21.6/−21.0", ""],
    ["6-month forward", "−19.0/−18.3", "", "−27.0/−26.2"],
    ["USD Libor", "", "1.266%", ""],
    ["EUR Libor", "", "1.814%", ""],
], "Libor values occupy merged cells across the last three date columns in source; centered here in column 3.")
table(4, 1, [
    ["", "One Month Ago", "Today"],
    ["Portfolio value of assets (USD)", "2,500,000", "2,650,000"],
    ["EUR/USD spot rate (bid–offer)", "0.8913/0.8914", "0.8875/0.8876"],
    ["One-month forward points (bid–offer)", "25/30", "20/25"],
], "Restores the final forward-points row omitted by OCR.")

table(5, 1, [
    ["Concept", "Details"],
    ["Base currency", "Long & Short 都针对分母上的币种"],
    ["Bid/Asked Rule", "Spot USD/EUR: 1.3648/1.3652; 30 days forward premium/discount = −5.6/−5.1 → 能读懂含义; 重点: AUD/EUR, sell EUR = buy AUD"],
], "Top source summary table, absent from dense-table candidate inventory.")
table(5, 2, [
    ["Concept", "Details"],
    ["Forward contracts", "Mark-to-market value: 用 forward 做 Mark-to-market value → Offsetting transactions → 计算; V_t = (FP_t − FP) × contract size / [1 + R × days/360]; discount using R_(X,T−t)"],
    ["FX swap ★", "Forward 到期后滚动近新合约，每次到期交割一次，使得现金流与 swap 很像，其实不是 swap"],
    ["Option basics", "Long Call 一个币种 = long put 另一个币种；了解 delta 变化 → 术语 50-Delta；重点：delta 越小 option 越便宜"],
], "Source includes a time-line diagram 0→t→T for the forward mark-to-market formula.")

table(7, 1, [
    ["Date", "UK Assets Value in GBP", "German Assets Value in EUR", "BRL/GBP", "BRL/EUR"],
    ["1/1/2013", "83,400,000", "55,000,000", "3.8729", "3.0359"],
    ["1/1/2014", "86,000,000", "51,000,000", "4.1025", "3.5142"],
])
table(8, 1, [["Country", "Percentage of Overall Portfolio", "February 1, 2019", "Foreign Asset Return", "February 1, 2020"]],
      "Header only on page 8; body continues on page 9.")
table(9, 1, [
    ["Germany", "45%", "USD/EUR = 1.10", "3.6%", "USD/EUR = 1.14"],
    ["UK", "25%", "USD/GBP = 1.30", "4.1%", "USD/GBP = 1.27"],
    ["Switzerland", "30%", "CHF/USD = 0.96", "−2.7%", "CHF/USD = 1.01"],
], "Continuation of the page 8 exhibit.")
table(10, 1, [
    ["Geography", "Portfolio Weight", "Asset Return", "Currency Return"],
    ["United States", "50%", "10.0%", "NA"],
    ["Eurozone", "25%", "5.0%", "2.0%"],
    ["Japan", "25%", "−3.0%", "4.0%"],
    ["Total", "100%", "", ""],
])
table(11, 1, [
    ["Country", "Expected risk for the foreign-currency asset", "Expected risk of exchange rate movements", "Expected correlation"],
    ["UK", "3%", "2%", "0.5"],
    ["Switzerland", "4%", "2%", "0.6"],
])

table(21, 1, [
    ["Expectation type", "Movement", "Action"],
    ["Relative currency", "Appreciation", "Reduce the hedge on or increase the long position in the currency"],
    ["Relative currency", "Depreciation", "Increase the hedge on or decrease the long position in the currency"],
    ["Volatility", "Rising", "Long straddle (or strangle)"],
], "First source grid of strategy summary; continuing rows in parser table 2.")
table(21, 2, [
    ["Volatility", "Falling", "Short straddle (or strangle)"],
    ["Market conditions", "Stable", "A carry trade"],
    ["Market conditions", "Crisis", "Discontinue the carry trade"],
])
table(21, 3, [
    ["Currency Pair", "Current Spot Rate", "Six-Month Forward Rate", "Six-Month Forecast Spot Rate"],
    ["BRL/AUD", "2.1046", "2.1523", "2.0355"],
    ["BRL/CHF", "2.5309", "2.4641", "2.5642"],
])
table(21, 4, [["Currency Pair", "Current Spot Rate", "Six-Month Forward Rate",
               "Six-Month Forecast Spot Rate", "Forward premium/discount", "Spot appreciation/depreciation"]],
      "Answer table header at page bottom; body continues on page 22.")
table(22, 1, [
    ["BRL/AUD", "2.1046", "2.1523", "2.0355", "2.27%", "−3.28%"],
    ["BRL/CHF", "2.5309", "2.4641", "2.5642", "−2.64%", "1.32%"],
], "Continuation of page 21 answer table.")
table(22, 2, [
    ["Maturity", "At Initiation", "Three Months Later", "At Maturity"],
    ["Spot (USD/EUR)", "1.3935/1.3983", "1.4106/1.4210", "1.4189/1.4289"],
    ["3-month forward", "−8.1/−7.6", "−21.6/−21.0", ""],
    ["6-month forward", "−19.0/−18.3", "−27.0/−26.2", ""],
    ["USD Libor", "", "1.266%", ""],
    ["EUR Libor", "", "1.814%", ""],
], "Distinct source repeat of page 3 exhibit: −27.0/−26.2 is in Three Months Later column on page 22, not At Maturity.")
table(23, 1, [
    ["Currency Pair", "Spot Rates", "Six-Month Forward Rates"],
    ["USD/EUR", "USD/EUR = 1.14", "USD/EUR = 1.20"],
    ["USD/GBP", "USD/GBP = 1.27", "USD/GBP = 1.31"],
    ["CHF/USD", "CHF/USD = 1.01", "CHF/USD = 1.05"],
])

table(25, 1, [
    ["If the hedge requires:", "Contango: F_(P/B) > S_(P/B), i_B < i_P", "Backwardation: F_(P/B) < S_(P/B), i_B > i_P"],
    ["A long forward", "Negative roll yield, which increases hedging cost and discourages hedging", "Positive roll yield, which decreases hedging cost and encourages hedging"],
    ["A short forward", "Positive roll yield, which decreases hedging cost and encourages hedging", "Negative roll yield, which increases hedging cost and discourages hedging"],
], "Additional text just above grid: roll yield = forward premium or discount; positive roll yield favors hedging, negative shifts away.")
table(26, 1, [
    ["Currency Pair", "Current Spot Rate", "Six-Month Forward Rate", "Six-Month Forecast Spot Rate"],
    ["BRL/AUD", "2.1046", "2.1523", "2.0355"],
    ["BRL/CHF", "2.5309", "2.4641", "2.5642"],
], "Removes duplicated BRL/CHF OCR text.")
table(27, 1, [
    ["USD/CHF Strike", "Put Option Price", "Call Option Price"],
    ["0.99", "$0.17", "$0.08"],
    ["0.98", "$0.15", "$0.10"],
    ["0.97", "$0.11", "$0.16"],
    ["0.96", "$0.09", "$0.18"],
    ["0.95", "$0.07", "$0.21"],
])

option_prices = [
    ["Exercise Price", "40", "35", "30", "25", "20"],
    ["3-month call option price", "0.56", "1.45", "4.05", "10.30", "12.42"],
    ["3-month put option price", "9.56", "5.20", "2.78", "1.56", "0.72"],
]
table(31, 1, option_prices)
table(32, 1, option_prices, "Source repeats the same Dropqik option-pricing exhibit.")
table(33, 1, [
    ["Company", "Share Price", "Call Premium", "Option Date/Strike", "Put Premium"],
    ["IZD", "93.93", "9.45", "April/87.50", "1.67"],
    ["", "", "2.67", "April/95.00", "4.49"],
    ["", "", "1.68", "April/97.50", "5.78"],
    ["QWY", "28.49", "4.77", "April/24.00", "0.35"],
    ["", "", "3.96", "April/25.00", "0.50"],
    ["", "", "0.32", "April/31.00", "3.00"],
    ["XDF", "74.98", "0.23", "February/80.00", "5.52"],
    ["", "", "2.54", "April/75.00", "3.22"],
    ["", "", "2.47", "December/80.00", "9.73"],
], "Restores omitted merged company and share-price cells in rows 1, 4 and 7.")
table(36, 1, [
    ["Exercise Price", "Market Call Price", "Call Delta", "Market Put Price", "Put Delta"],
    ["$55.00", "$12.83", "1.00", "$0.24", "−0.05"],
    ["$65.00", "$3.65", "0.91", "$1.34", "−0.29"],
    ["$67.50", "$1.99", "0.63", "$2.26", "−0.42"],
    ["$70.00", "$0.91", "0.37", "$3.70", "−0.55"],
    ["$80.00", "$0.03", "0.02", "$12.95", "−0.76"],
], "Source note: each option has 106 days remaining until expiration.")
table(37, 1, [
    ["Call Vega", "Call Delta", "Call Premium", "Exercise Price", "Put Premium", "Put Delta", "Put Vega"],
    ["0.198", "0.761", "23.05", "490", "2.82", "−0.346", "0.198"],
    ["0.214", "0.651", "15.55", "500", "5.26", "−0.421", "0.214"],
    ["0.320", "0.506", "9.70", "510", "9.22", "−0.514", "0.320"],
    ["0.225", "0.382", "5.75", "520", "15.65", "−0.612", "0.225"],
    ["0.190", "0.272", "3.40", "530", "22.80", "−0.745", "0.190"],
    ["0.175", "0.213", "2.51", "540", "31.30", "−0.891", "0.175"],
], "Source note: BKLN current stock price = $510.40.")
table(41, 1, [
    ["Exercise price", "Market call price", "Market put price", "Implied call volatility", "Implied put volatility"],
    ["11,200", "526.00", "61.90", "5.87", "17.72"],
    ["11,400", "365.45", "102.60", "10.80", "17.01"],
    ["11,600", "240.00", "165.80", "12.26", "16.44"],
    ["11,800", "135.00", "213.00", "12.14", "16.39"],
    ["12,000", "65.80", "370.00", "11.98", "16.56"],
])
table(43, 1, [
    ["Total Portfolio", "Stocks", "Beta", "Bonds", "Modified Duration"],
    ["United States", "35%", "1.2", "65%", "5.8"],
    ["Europe", "40%", "1.15", "60%", "6.5"],
])
table(43, 2, [
    ["Hannah Dufﬁ’s Portfolio on January 1, 2019", "", "", "", ""],
    ["Total Portfolio", "Stocks", "Stocks", "Bonds", "Bonds"],
    ["United States USD 50 million", "35%", "USD 17.5 million", "65%", "USD 32.5 million"],
    ["Europe EUR 50 million", "40%", "EUR 20 million", "60%", "EUR 30 million"],
    ["Hannah Dufﬁ’s Portfolio on January 1, 2020", "", "", "", ""],
    ["Total Portfolio", "Stocks", "", "Bonds", ""],
    ["United States USD 50 million", "35%", "USD 17.5 million", "65%", "USD 32.5 million"],
], "The parser merges two physical calculation tables on this page into table_index 2; row 1 of second table continues on page 44.")
table(44, 1, [
    ["Europe EUR 50 million", "37%", "EUR 20 million", "63%", "EUR 34 million"],
    ["Rebalancing Targets", "", "", "", ""],
    ["Europe EUR 54 million", "40%", "EUR 21.6 million", "60%", "EUR 32.4 million"],
], "Continuation of the January 1, 2020 calculation table from page 43; 37% and 63% are source values.")

table(48, 1, [
    ["Managing Equity Risk", ""],
    ["Equity Swaps (total return swap) ★★", "Stock portfolio → Firm → Swap dealer; firm pays quarterly return to S&P and receives 7%/4 fixed"],
    ["Equity Forwards and Futures ★★★", "N_f = ((β_T − β_S)/β_f) × (S/F); cash securitization, cash equitization, cash overlay; calculate combined rate of return and effective beta"],
], "Visual source has arrows and a three-node flow diagram. Preserve arrow directions and formula when integrating.")
table(48, 2, [
    ["Asset Allocation Using Futures ★★★", "Equity ↔ Cash (Beta=0, MD=0) ↔ Bonds"],
    ["Asset Allocation Using Futures ★★★", "Mid-cap equity ↔ Cash (Beta=0) ↔ Small-cap equity"],
    ["Asset Allocation Using Swaps ★★★", "Equity swap: receive the total return of the S&P 500 and make a floating payment (MRR)"],
    ["Asset Allocation Using Swaps ★★★", "Fixed-income swap: pay the total return of the bond and receive floating payments (MRR)"],
], "Transcribed arrows and labels from the lower part of the source infographic.")
table(49, 1, [
    ["Managing Currency Exposure", ""],
    ["Currency Swaps (Cross-Currency Basis Swap) ★★★ — Definition", "Exchange notional principals because goal is to issue at a more favorable funding rate and swap back to currency of choice"],
    ["Currency Swaps (Cross-Currency Basis Swap) ★★★ — Definition", "Floating for floating; basis quoted on non-USD leg. Paying the basis means borrowing the other currency versus lending USD; receiving it means lending the other currency versus borrowing USD."],
], "Source paragraph is split across OCR prose and parser table 1; replace/merge carefully to avoid duplicate words.")
table(49, 2, [
    ["Currency Swaps — Common use", "When demand for US dollars is strong, use a cross-currency swap to lend an equivalent amount of US dollars and buy yen; buy short-term Japanese government debt; pay yen and receive USD each period; at maturity swap equivalent yen back into USD."],
    ["Currency Forwards and Futures", "Foreign currency receipt → sell forward contract on domestic currency/foreign currency"],
    ["Currency Forwards and Futures", "Foreign currency payment → buy forward contract on domestic currency/foreign currency"],
], "The final two lines are visibly below the parser's detected table but in the same infographic.")
table(50, 1, [
    ["Shapes of the VIX Futures Term Structure", "Flat: volatility expected to remain stable over near to long term"],
    ["Shapes of the VIX Futures Term Structure", "Backwardation: more volatility expected in short term, so shorter-term futures have higher prices than longer-term futures"],
    ["Shapes of the VIX Futures Term Structure", "Contango: upward-sloping curve and higher longer-term VIX futures prices; expectation that VIX will rise"],
    ["Shapes of the VIX Futures Term Structure", "VIX futures converge to spot VIX as expiration approaches"],
    ["Shapes of the VIX Futures Term Structure", "In contango (backwardation), unchanged volatility expectations pull futures toward VIX spot and futures decrease (increase) as expiration approaches"],
], "Source infographic splits these lines across OCR prose and parser table 1; avoid duplicating surrounding prose.")
table(50, 2, [
    ["The VIX carry roll down ★★★", "Daily roll = (front-month VIX futures price − VIX spot price) / number of business days until VIX futures settlement"],
    ["The VIX carry roll down ★★★", "If basis declines linearly, in contango (backwardation) a trader long VIX futures realizes roll-down losses (profits)"],
    ["ETNs", "Volatility ETPs hold a mix of VIX futures, adjusted daily to keep portfolio average time to expiration constant"],
    ["ETNs", "Daily rebalancing: sell shorter-term futures and buy longer-dated futures"],
    ["ETNs", "In contango, cost of rolling over hedges (negative carry) increases"],
])
table(51, 1, [
    ["Variance Swaps ★★★", ""],
    ["Payoff at settlement", "Variance notional = Vega notional / (2 × strike price)"],
    ["Payoff at settlement", "Settlement amount_T = N_Vega × [(σ² − X²)/(2 × strike price)] = N_variance × (σ² − X²) → buyer"],
    ["Payoff at settlement", "Payoff of a variance swap is convex in volatility"],
    ["Value of variance swap", "VarSwap_t = Variance notional × PV_t(T) × {(t/T)×[RealizedVol(0,t)]² + ((T−t)/T)×[ImpliedVol(t,T)]² − Strike²}"],
    ["Value of variance swap", "ImpliedVol(t,T) = fair strike of a new (T−t) variance swap"],
], "OCR had lost squared exponents and most of the equation. All symbols and terms checked against source image.")


def main() -> None:
    keys = [(item["page"], item["table_index"]) for item in tables]
    assert len(keys) == len(set(keys)), "duplicate reviewed table"
    assert set(page for page, _ in keys) | {2} == set(PAGES)
    assert all(row and all(isinstance(cell, str) for cell in row)
               for item in tables for row in item["rows"])
    result = {
        "reviewed_pages": [{"file_contains": FILE, "pages": PAGES}],
        "tables": tables,
        "false_positives": false_positives,
        "notes": [
            {"file_contains": FILE, "page": 5,
             "text": "A separate two-column Exhibit 1 Select Market Quotes appears below the summary graphic: USD/EUR spot 1.1930; one-year USD/EUR forward bid–offer 1.2065–1.2090. The parser did not index it as a table, but the source values must be retained."},
            {"file_contains": FILE, "page": 48,
             "text": "The Managing Equity Risk block uses arrows and a flow diagram; table text records its semantic content but the diagram itself may warrant a genuine figure crop."},
        ],
    }
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    print(f"Wrote {OUTPUT}: {len(PAGES)} pages, {len(tables)} source tables, "
          f"{sum(len(item['rows']) for item in tables)} verified rows, "
          f"{len(false_positives)} contents false positives")


if __name__ == "__main__":
    main()
