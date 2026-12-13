from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
import re

p = ROOT / 'extracted_files' / 'Pathway-Portfolio Management 笔记.tex'
s = p.read_text()
marker = r'\medskip\noindent\textit{Embedded material from the original page:}\par'

def replace_ocr(page, occurrence, replacement):
    global s
    a0 = s.index(r'\section*{Original page ' + str(page) + '}')
    b0 = s.find(r'\clearpage', a0)
    if b0 < 0: b0 = len(s)
    seg = s[a0:b0]
    pos = -1
    for _ in range(occurrence + 1): pos = seg.index(marker, pos + 1)
    a = pos + len(marker)
    m = re.match(r'(?:\n\{\\small\\noindent [^\n]*\\par\})+', seg[a:])
    if not m: raise RuntimeError((page, occurrence))
    b = a + len(m.group())
    seg = seg[:a] + '\n' + replacement + seg[b:]
    s = s[:a0] + seg + s[b0:]

replace_ocr(29, 0, r'''\textbf{Style classification.} Assign each stock a value score and a growth score. Their difference is the net style score: strongly negative denotes value, strongly positive denotes growth, and near zero denotes core.
\begin{center}\scriptsize
\begin{tabular}{p{.37\linewidth}rp{.37\linewidth}r}
\hline
Value-score component & Weight & Growth-score component & Weight\\\hline
Forward-looking: price/projected earnings & 50\% & Forward-looking: long-term projected earnings growth & 50\%\\
Historical: price/book & 12.5\% & Historical earnings growth & 12.5\%\\
Price/sales & 12.5\% & Sales growth & 12.5\%\\
Price/cash flow & 12.5\% & Cash-flow growth & 12.5\%\\
Dividend yield & 12.5\% & Book-value growth & 12.5\%\\\hline
\end{tabular}
\end{center}''')

replace_ocr(29, 1, r'''\begin{center}\footnotesize
\begin{tabular}{p{.42\linewidth}p{.42\linewidth}}
\hline
Value style & Growth style\\\hline
Book-value-to-price ratio & Long-term forward EPS growth rate\\
12-month forward earnings-to-price ratio & Short-term forward EPS growth rate\\
Dividend yield & Current internal growth rate\\
 & Long-term historical EPS growth trend\\
 & Long-term historical sales-per-share growth\\\hline
\end{tabular}
\end{center}
Z-scores for each variable are aggregated to characterize a stock's style. For example, a value inclusion factor of 0.6 implies 60\% inclusion in the value index and 40\% in the growth index.''')

replace_ocr(53, 0, r'''BM has a single liability with present value \$100 million due in eight years and is comparing three bond portfolios:
\begin{center}\small
\begin{tabular}{lrrr}
\hline
 & Portfolio 1 & Portfolio 2 & Portfolio 3\\\hline
Market value & \$100m & \$100.5m & \$100.4m\\
Average time to maturity & 11.2 years & 9.2 years & 9 years\\
Macaulay duration & 9.8 & 8 & 8\\
Convexity & 154.11 & 139.15 & 130\\\hline
\end{tabular}
\end{center}''')

replace_ocr(91, 0, r'''BM expects the government yield curve to flatten over six months and chooses a duration-neutral flattener using zero-coupon bonds.
\begin{center}\scriptsize
\begin{tabular}{lrrrrrr}
\hline
Initial position & Yield & Price & Notional (€m) & Modified duration & BPV & Convexity\\\hline
Short 2-year & -0.65\% & €101.313 & -83.24 & 2.013 & (€16,975) & 6.1\\
Long 10-year & 0.04\% & €99.601 & 17.05 & 9.996 & €16,977 & 110\\\hline
\end{tabular}
\end{center}
After six months:
\begin{center}\small
\begin{tabular}{lrrrrr}
\hline
Position & Yield & Price & Notional (€m) & Modified duration & Convexity\\\hline
Short 1.5-year & -0.63\% & €100.95 & -83.24 & 1.51 & 3.8\\
Long 9.5-year & -0.20\% & €101.92 & 17.05 & 9.52 & 100.2\\\hline
\end{tabular}
\end{center}''')

replace_ocr(98, 0, r'''\textbf{Key-rate duration comparison.}
\begin{center}\small
\begin{tabular}{lrrr}
\hline
Tenor & Active portfolio & Benchmark index & Difference\\\hline
2 years & -0.532 & 0.738 & -1.270\\
5 years & 0.324 & 1.688 & -1.364\\
10 years & 5.181 & 2.747 & 2.434\\
30 years & 1.142 & 2.162 & -1.020\\
Portfolio & 6.115 & 7.335 & -1.220\\\hline
\end{tabular}
\end{center}
The sum of key-rate durations is effective duration, used for parallel yield-curve shifts.''')

bond_data = r'''\begin{center}\small
\begin{tabular}{lrrrr}
\hline
Issuer & Term & Coupon & Yield & Modified duration\\\hline
Bank & 8 years & 2.75\% & 2.68\% & 7.10\\
Government & 7 years & 1.50\% & 1.39\% & 6.61\\
Government & 10 years & 1.625\% & 1.66\% & 9.16\\\hline
\end{tabular}
\end{center}'''

replace_ocr(109, 0, r'''\textbf{Yield-spread and G-spread example.} A portfolio manager compares these annual-coupon bonds:
''' + bond_data + r'''
Calculate the bank bond's yield spread and G-spread. Then assume the 10-year government yield rises 15 bps while the 7-year yield does not change; calculate the bank bond's percentage price change if each spread stays constant.''')

replace_ocr(111, 0, r'''\textbf{I-spread and ASW example.} A portfolio manager compares these annual-coupon bonds:
''' + bond_data + r'''
With 7- and 10-year swap spreads of 15 and 20 bps above the respective government yields, calculate the bank bond's asset-swap spread and I-spread and interpret their difference.''')

replace_ocr(127, 0, r'''An investor wants to overweight the bond rating with the highest expected excess return over the next 12 months, assuming unchanged spread duration:
\begin{center}\scriptsize
\begin{tabular}{lrrrrr}
\hline
Rating & Current OAS & Expected $\Delta$OAS & EffSpreadDur & Expected loss & Expected excess return\\\hline
A & 1.05\% & -0.25\% & 5.5 & 0.06\% & 2.37\%\\
Baa & 1.35\% & -0.35\% & 6.0 & 0.30\% & 3.15\%\\
Ba & 2.45\% & -0.50\% & 4.5 & 0.60\% & 4.10\%\\
B & 3.50\% & -0.75\% & 4.0 & 3.00\% & 3.50\%\\\hline
\end{tabular}
\end{center}
Expected excess return is approximately \(\mathrm{OAS}_0-\mathrm{EffSpreadDur}\,\Delta\mathrm{OAS}-\mathrm{POD}\times\mathrm{LGD}\). Ba has the highest expected excess return (4.10\%).''')

replace_ocr(130, 0, r'''\begin{center}\footnotesize
\begin{tabular}{p{.39\linewidth}p{.47\linewidth}}
\hline
Description & Up-front premium\\\hline
CDS spread = fixed coupon & None\\
CDS spread $<$ fixed coupon & Protection buyer receives \((\text{fixed coupon}-\text{CDS spread})\times\mathrm{EffSpreadDur}_{CDS}\)\\
CDS spread $>$ fixed coupon & Protection buyer pays \((\text{CDS spread}-\text{fixed coupon})\times\mathrm{EffSpreadDur}_{CDS}\)\\\hline
\end{tabular}
\end{center}''')

replace_ocr(132, 0, r'''An investor underweights a French media and telecom issuer while maintaining sector credit allocation by overweighting a BBB-rated German competitor:
\begin{center}\small
\begin{tabular}{lrrr}
\hline
Issuer & Tenor & CDS spread & Effective spread duration\\\hline
French media and telecom & 5 years & 110 bps & 4.697\\
German media and telecom & 5 years & 130 bps & 4.669\\\hline
\end{tabular}
\end{center}
Specify the long/short CDS strategy and calculate its return if the French spread widens 10 bps and the German spread narrows 25 bps on €10 million notionals.''')

replace_ocr(133, 0, r'''The investor positions for a steepening of a German media and telecom issuer's credit curve:
\begin{center}\small
\begin{tabular}{lrrr}
\hline
Issuer & Tenor & CDS spread & Effective spread duration\\\hline
German media and telecom & 5 years & 130 bps & 4.669\\
German media and telecom & 10 years & 175 bps & 8.680\\\hline
\end{tabular}
\end{center}
Describe the long/short CDS strategy for a €10 million 10-year notional and calculate the return if the 5-year spread rises 10 bps and the 10-year spread rises 20 bps.''')

replace_ocr(134, 0, r'''\textbf{Options on CDS indexes.}
\begin{center}\footnotesize
\begin{tabular}{p{.19\linewidth}p{.29\linewidth}p{.25\linewidth}p{.17\linewidth}}
\hline
Instrument & Description & Targeted return & Exposure\\\hline
Payer option & Buyer pays a premium for the right to buy protection (pay coupons) at a future date & $\max(\text{spread at expiry}-\text{strike},0)-\text{premium}$ & Short credit-spread exposure\\
Receiver option & Buyer pays a premium for the right to sell protection (receive coupons) at a future date & $\max(\text{strike}-\text{spread at expiry},0)-\text{premium}$ & Long credit-spread exposure\\\hline
\end{tabular}
\end{center}''')

replace_ocr(137, 0, r'''\textbf{Cash-based credit-strategy example.} A Sydney investor compares A-rated Australian option-free bonds:
\begin{center}\small
\begin{tabular}{lrrr}
\hline
Debt term & Coupon & YTM & Price\\\hline
5 years & 1.00\% & 1.00\% & 100.000\\
10 years & 1.35\% & 1.25\% & 100.937\\
15 years & 2.00\% & 1.95\% & 100.648\\\hline
\end{tabular}
\end{center}
The 5-, 10-, and 15-year Australian government yields and coupons are 0.50\%, 0.75\%, and 1.10\%, respectively. All bonds pay semiannual coupons. With benchmark yields and credit spreads expected to stay stable for six months, the manager overweights the issuer's 15-year bond versus its 10-year bond by AUD 50 million face value. Calculate the rolldown-strategy return and its benchmark-yield and credit-spread components.''')

replace_ocr(138, 0, r'''\textbf{Derivative-based credit-strategy example.} The investor takes a long credit-risk position in the issuer's 10-year single-name CDS for one year:
\begin{center}\small
\begin{tabular}{lrr}
\hline
Tenor & CDS spread & Effective spread duration\\\hline
5 years & 130 bps & 4.669\\
10 years & 175 bps & 8.680\\\hline
\end{tabular}
\end{center}
Describe the CDS rolldown strategy and calculate the one-year euro return on a €10 million position, assuming an annual coupon payment and a nine-year effective spread duration of 7.91.''')

p.write_text(s)
print('Updated remaining numeric and comparison tables')
