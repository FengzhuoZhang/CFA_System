from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
path = ROOT / 'extracted_files' / 'Pathway-Portfolio Management 题库.tex'
text = path.read_text()

def replace_solution_table(label: str, solution: str, replacement: str, count: int = 1) -> None:
    global text
    start_section = text.index(label)
    start_solution = text.index(solution, start_section)
    next_question = text.find(r'\hypertarget{question-', start_solution + len(solution))
    start = text.index(r'\begin{longtable}', start_solution)
    end = start
    for _ in range(count):
        end = text.index(r'\end{longtable}', end) + len(r'\end{longtable}')
    assert next_question < 0 or end < next_question, label
    text = text[:start] + replacement + text[end:]

replace_solution_table(
    r'\subsection{Question 13}\label{question-13-6}',
    r'\textbf{Solution 13}',
    r'''\textbf{Greatest execution risk: XYZ.} The XYZ trade exhibits the greatest execution risk because XYZ has the highest price volatility of the three stocks. Execution risk is the risk of an adverse price movement occurring over the trading horizon owing to a change in the fundamental value of the security or because of trading-induced volatility. Execution risk is often proxied by price volatility. Securities with higher levels of price volatility have greater exposure to execution risk than securities with lower price volatility.

\textbf{Greatest market impact: ABC.} The ABC trade exhibits the greatest market impact risk as it represents the highest percentage of ADV (\(45{,}000/195{,}000=23.07\%\)). The permanent component of the price change associated with trading an order is the market price impact caused by the information content of the trade. The larger the size of the trade expressed as a percentage of ADV, the larger the expected market impact cost.''',
)
replace_solution_table(
    r'\subsection{Question 21}\label{question-21-3}',
    r'\textbf{Solution 21}',
    r'''\textbf{Answer: Pre-Trade.} A pre-trade benchmark is a reference price that is known before the start of the period over which trading will take place. For example, pre-trade benchmarks include decision price, previous close, opening price, and arrival price. A pre-trade benchmark is often specified by portfolio managers who are buying or selling securities on the basis of decision prices. In this case, Bradley's target price had been set based on his valuation principles before the opening, whereas waiting for the other benchmarks as inputs would result in the perceived opportunity expiring before it could be exploited.

For Bradley and his trader, two of these pre-trade benchmarks are potentially appropriate. Those are either the decision price, which was the price when Bradley made the decision to buy or sell the security, or the arrival price, which is the price of the security at the time the order is entered into the market for execution. Portfolio managers who are buying or selling on the basis of alpha expectations or a current market mispricing will often specify an arrival price benchmark.''',
)
replace_solution_table(
    r'\subsection{Question 24}\label{question-24-2}',
    r'\textbf{Solution 24}',
    r'''\textbf{Answer: TWAP.} Regarding Bean's alternatives, VWAP and TWAP algorithms release orders to the market following a time-specified schedule, trading a predetermined number of shares within the specified time interval (e.g., one day). Following a fixed schedule, as VWAP algorithms do, however, may not be optimal for certain stocks because such algorithms may not complete the order in cases where volumes are low. Furthermore, while POV algorithms incorporate real-time volume by following (or chasing) volumes, they may not complete the order within the time period specified.

TWAP algorithms, which send the same number of shares and the same percentage of the order to be traded in each time period, will help ensure the specified number of shares are executed within the specified time period. Given Bean's stated priority of complete execution in one day, he is likely to use a TWAP algorithm for the Dynopax sell order.''',
)
replace_solution_table(
    r'\subsection{Question 25}\label{question-25-2}',
    r'\textbf{Solution 25}',
    r'''\textbf{Comment 1: Incorrect.} Regardless of the trading venue, transactions and quantities are always reported.

\textbf{Comment 2: Correct.} Dark pools provide anonymity because no pre-trade transparency exists. Exchanges are known as lit markets (as opposed to dark markets) because they provide pre-trade transparency---namely, limit orders that reflect trader intentions for trade side (buy or sell), price, and size. However, with a dark pool, there is less certainty of execution as compared to an exchange.''',
    count=2,
)
replace_solution_table(
    r'\subsection{Question 1}\label{question-1-7}',
    r'\textbf{Solution 1}',
    r'''\textbf{Selected asset classes: Cash and private equity.} As part of effective portfolio management, rebalancing disciplines, such as calendar rebalancing and percent-range rebalancing, are intended to control risk relative to the strategic asset allocation. In these cases, pre-specified tolerance bands for asset-class weights are used. The size or width of the bands should consider the underlying volatility of each investment category to minimize transaction costs. This means more-volatile investment categories usually have wider rebalancing bands.

\textbf{Cash rebalancing:} In reply to the university investment committee as it performs its quarterly assessment, Bookman notes that the cash asset classes have the lowest standard deviation with one of the widest rebalancing-band policies. The cash rebalancing band should be evaluated and suitably reduced.

\textbf{Private equity rebalancing:} The private equity asset class also has the highest standard deviation with one of the tightest rebalancing-band policies. The private equity rebalancing band should be evaluated and suitably expanded.''',
)
replace_solution_table(
    r'\subsection{Question 3}\label{question-3-7}',
    r'\textbf{Solution 3}',
    r'''\textbf{Statement 1: Incorrect.} Statement 1 is incorrect because of a misunderstanding of the characteristics of particular investments. The endowment should shift funds into private equity and real estate because these asset classes generally offer a higher return potential due to higher liquidity premiums. However, within these asset classes, the endowment should target longer-term investments, not shorter-term ones. Longer-term investments tend to be the most illiquid and offer the highest liquidity premium. Quantitative estimates for the illiquidity premium suggest evidence of a positive illiquidity premium in private equity and private real estate and of illiquidity premium size being positively correlated to the length of the illiquidity horizon.

\textbf{Statement 2: Incorrect.} Statement 2 is incorrect because of a misinterpretation of the effects of the illiquidity premium. Heard's statement on public equities is partially true, but it does not rely on a fully defensible basis for an investment recommendation. While a significant body of literature documents a positive relationship between lack of liquidity and expected returns in the case of public equity, overall it is difficult to isolate the illiquidity premium with precision and separate its effects from such other risk factors as the market, value, and size in the case of equity investments. Furthermore, estimates of the illiquidity premium are based on broad market indexes, yet an investor in these asset classes would typically invest in only a small subset of the universe, with the result that individual investment experience could be very different and more susceptible to idiosyncratic factors. These challenges further emphasize the importance of liquidity budgeting in facilitating capture of the illiquidity premium while controlling for risk.''',
)
replace_solution_table(
    r'\subsection{Question 12}\label{question-12-7}',
    r'\textbf{Solution 12}',
    r'''\textbf{Answer: Derivatives market.} The Foundation's investment team should execute the rebalancing in the derivatives market rather than the cash market. The team could, for example, establish a 1.2\% long position in the S\&P 500 Index using short-term S\&P 500 futures to rebalance the US public equities asset class back to its policy allocation corridor.

Execution in the derivatives market offers the following advantages:
\begin{itemize}
\item Quick implementation
\item Flexibility to tactically adjust exposure and quickly reverse decisions
\item Ability to leave external managers in place
\item High levels of liquidity
\end{itemize}
The team views the sell-off as temporary and is pleased with external manager performance. This suggests that a short-term rebalancing approach is warranted rather than reallocating among managers. Execution in the derivatives market will enable quick rebalancing while leaving current allocations in place.

The sell-off has increased the significance of liquidity and flexibility. The derivatives market offers flexibility to quickly adjust market exposures with high levels of liquidity. While derivatives can present tracking error and operational risks, the expected short-term nature of the rebalancing serves to contain their effects. The benefits to be gained using derivatives appear to more than outweigh the associated cost and risk.''',
)

path.write_text(text)
print('Proofread seven dense Pathway question-bank solution tables')
