from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
import re

p = ROOT / 'extracted_files' / 'Pathway-Portfolio Management 笔记.tex'
s = p.read_text().replace(r'\graphicspath{{pictures/}{processed_files/pictures/}}',
                          r'\graphicspath{{pictures/}{extracted_files/pictures/}}')
marker = r'\medskip\noindent\textit{Embedded material from the original page:}\par'

def replace_ocr(page, occurrence, replacement):
    global s
    page_start = s.index(r'\section*{Original page ' + str(page) + '}')
    page_end = s.find(r'\clearpage', page_start)
    if page_end < 0: page_end = len(s)
    seg = s[page_start:page_end]
    pos = -1
    for _ in range(occurrence + 1):
        pos = seg.index(marker, pos + 1)
    a = pos + len(marker)
    # The embedded OCR text is emitted as one line per small paragraph.
    m = re.match(r'(?:\n\{\\small\\noindent [^\n]*\\par\})+', seg[a:])
    if not m:
        raise RuntimeError(f'No OCR lines on page {page}, block {occurrence}')
    b = a + len(m.group())
    seg = seg[:a] + '\n' + replacement + seg[b:]
    s = s[:page_start] + seg + s[page_end:]

replace_ocr(1, 0, r'''\begin{center}\footnotesize
\begin{tabular}{p{.16\linewidth}p{.75\linewidth}}
\hline
Factor & Description\\\hline
Growth & High-performing companies with above-average net-income growth and high P/E ratios.\\
Value (HML) & Mature companies with stable net income or a cyclical downturn; often low P/B and P/E ratios and high dividend yields.\\
Size (SMB) & Smaller firms with low float-adjusted market capitalization.\\
Yield & Dividend yield relative to other stocks (D/P); high-dividend stocks may earn excess returns when interest rates are low.\\
Momentum (WML) & Stocks whose prices rose above average in the prior period may continue to rise.\\
Quality & Consistent earnings and dividend growth, high cash flow relative to earnings, and low debt-to-equity ratios.\\
Volatility & Low volatility may reduce downside risk; volatility is commonly measured by the standard deviation of stock returns.\\\hline
\end{tabular}
\end{center}''')

replace_ocr(12, 0, r'''\begin{center}\footnotesize
\begin{tabular}{p{.22\linewidth}p{.33\linewidth}p{.33\linewidth}}
\hline
 & Fundamental & Quantitative\\\hline
Style & Subjective & Objective\\
Decision-making process & Discretionary & Systematic, non-discretionary\\
Primary resources & Human skill, experience, judgment & Expertise in statistical modeling\\
Information used & Research on company, industry, and economy & Data and statistics\\
Analysis focus & Conviction in stock-, sector-, or region-based selection & Variables applied broadly across many securities\\
Orientation to data & Forecast corporate parameters and form company views & Draw conclusions from historical data\\
Portfolio construction & Judgment and conviction within risk limits & Optimizers\\
Monitor and rebalance & Continuous monitoring; may rebalance at any time & Regular-interval rebalancing\\\hline
\end{tabular}
\end{center}''')

replace_ocr(15, 0, r'''\textbf{Example: fundamental investment disciplines.}
\begin{center}\scriptsize
\resizebox{\linewidth}{!}{\begin{tabular}{lrrrrll}
\hline
Company & Price & 12-month forward EPS & 3-year EPS growth & Dividend yield & Industry sector & Sector average P/E\\\hline
A & 50 & 5 & 20\% & 1\% & Industrial & 10\\
B & 56 & 2 & 2\% & 0\% & Information technology & 35\\
C & 22 & 10 & -5\% & 2\% & Consumer staples & 15\\
D & 32 & 2 & 2\% & 8\% & Utilities & 16\\\hline
\end{tabular}}
\end{center}
Using only these data, match each stock to an investment discipline: B to relative value (P/E 28 versus sector 35), D to income investing (highest dividend yield), A to GARP (20\% forecast growth at P/E 10), and C to deep value (P/E 2.2, but negative expected EPS growth).''')

replace_ocr(27, 0, r'''\textbf{Pearson IC versus Spearman rank IC.}
\begin{center}\small
\begin{tabular}{lrrrr}
\hline
Stock & Factor score & Next-month return & Factor rank & Return rank\\\hline
A & -1.45 & -3.00\% & 9 & 8\\
B & -1.16 & -0.60\% & 8 & 7\\
C & -0.60 & -0.50\% & 7 & 6\\
D & -0.40 & -0.48\% & 6 & 5\\
E & 0.00 & 1.20\% & 5 & 4\\
F & 0.40 & 3.00\% & 4 & 3\\
G & 0.60 & 3.02\% & 3 & 2\\
H & 1.16 & 3.05\% & 2 & 1\\
I & 1.45 & -8.50\% & 1 & 9\\\hline
\end{tabular}
\end{center}
Pearson IC: -0.80\%. Spearman rank IC: 40.00\%.''')

replace_ocr(33, 0, r'''\[
E(R_A)=\mathrm{IC}\sqrt{\mathrm{BR}}\,\sigma_{R_A}\,\mathrm{TC},\qquad
\text{Active share}=\frac12\sum_{i=1}^{n}|w_{P,i}-w_{B,i}|.
\]
\begin{center}\scriptsize
\begin{tabular}{llrrrr}
\hline
Case & Stock & Portfolio weight & Benchmark weight & Underweight & Overweight\\\hline
Extreme, active share 0 & A & 0.3 & 0.3 & 0 & 0\\
 & B & 0.3 & 0.3 & 0 & 0\\
 & C & 0.4 & 0.4 & 0 & 0\\\hline
Extreme, active share 1 & A & 0 & 0.5 & 0.5 & 0\\
 & B & 0 & 0.5 & 0.5 & 0\\
 & C & 1 & 0 & 0 & 1\\\hline
Normal, active share 0.2 & A & 0.5 & 0.3 & 0 & 0.2\\
 & B & 0.2 & 0.3 & 0.1 & 0\\
 & C & 0.3 & 0.4 & 0.1 & 0\\\hline
Normal, active share 0.3 & A & 0.3 & 0.5 & 0.2 & 0\\
 & B & 0.4 & 0.5 & 0.1 & 0\\
 & C & 0.3 & 0 & 0 & 0.3\\\hline
\end{tabular}
\end{center}''')

replace_ocr(43, 0, r'''\textbf{Approaches and their use of building blocks.}
\begin{center}\footnotesize
\begin{tabular}{p{.17\linewidth}p{.34\linewidth}p{.34\linewidth}}
\hline
 & Top-down & Bottom-up\\\hline
Systematic & Emphasizes macro factors; factor timing; diversified. & Emphasizes security-specific factors; no factor timing; diversified.\\
Discretionary & Emphasizes macro factors; factor timing; diversified or concentrated, depending on strategy and style. & Emphasizes firm-specific characteristics or factors; potential factor timing; diversified or concentrated, depending on strategy and style.\\\hline
\end{tabular}
\end{center}''')

replace_ocr(44, 0, r'''\begin{center}\footnotesize
\begin{tabular}{p{.26\linewidth}p{.30\linewidth}p{.30\linewidth}}
\hline
 & Absolute framework & Relative framework\\\hline
Objective function & Maximize Sharpe ratio & Maximize information ratio\\
Sector/security-weight constraint & Maximum position size & Maximum deviation from benchmark\\
Risk constraint & Maximum portfolio volatility & Maximum tracking error (active risk)\\
Market-capitalization constraint & Mandate-set maximum/minimum & Mandate-set maximum/minimum\\\hline
\end{tabular}
\end{center}''')

replace_ocr(48, 0, r'''\textbf{Illustrative long/short portfolio structures (percent of capital).}
\begin{center}\small
\begin{tabular}{lrrrrr}
\hline
Structure & Long & Short & Cash & Gross exposure & Net exposure\\\hline
Long only & 100 & 0 & 0 & 100 & 100\\
130/30 long extension & 130 & 30 & 0 & 160 & 100\\
Market neutral, low risk & 50 & 50 & 100 & 100 & 0\\
Market neutral, higher risk & 100 & 100 & 100 & 200 & 0\\
Directional, low risk & 80 & 40 & 60 & 120 & 40\\
Net short & 40 & 100 & 160 & 140 & -60\\\hline
\end{tabular}
\end{center}
\textbf{Chen's questions:} Long/short investing seeks alpha from both long and short positions. Gross exposure measures total risk exposure. In these examples, net exposure equals 100\% minus cash, and gross plus net exposure equals twice the long position.''')

replace_ocr(51, 0, r'''\begin{center}\scriptsize
\begin{tabular}{p{.09\linewidth}p{.11\linewidth}p{.11\linewidth}p{.27\linewidth}p{.29\linewidth}}
\hline
Liability type & Amount & Timing & Examples & Interest-rate-risk measure\\\hline
Type I & Known & Known & Traditional fixed-income bond without embedded options & Macaulay duration, modified duration, money duration, and PVBP\\
Type II & Known & Uncertain & Callable and putable bonds; term life insurance policy & Effective duration\\
Type III & Uncertain & Known & Floating-rate note; inflation-protected securities & Model of uncertain cash-flow amount and assumed yield curve\\
Type IV & Uncertain & Uncertain & Property and casualty insurance & Model of uncertain amount and timing of cash flows and assumed yield curve\\\hline
\end{tabular}
\end{center}''')

replace_ocr(64, 0, r'''\begin{center}\small
\begin{tabular}{p{.43\linewidth}p{.43\linewidth}}
\hline
Multiple liabilities & Single liability\\\hline
\(MV_A\geq PV_L\) & \(MV_A\geq PV_L\)\\
\(BPV_A=BPV_L\) & \(\mathrm{MacD}_A=\mathrm{Horizon}_L=\mathrm{MacD}_L\)\\
\(C_A>C_L\) and \(\mathrm{Dis}_A>\mathrm{Dis}_L\) & Minimize \(C_A\), so \(C_A\to C_L\)\\\hline
\end{tabular}
\end{center}''')

replace_ocr(86, 0, r'''\begin{center}\footnotesize
\begin{tabular}{p{.16\linewidth}p{.19\linewidth}p{.25\linewidth}p{.25\linewidth}}
\hline
Goal & Strategy & Description & Return concerns\\\hline
Synthetically increase portfolio duration & Long futures position & Buy contract for future bond delivery & Daily mark-to-market valuation; up-front margin costs\\
Synthetically increase portfolio duration & Receive-fixed swap & Fixed-rate receiver on an interest-rate swap & Swap carry; up-front and mark-to-market collateral\\\hline
\end{tabular}
\end{center}''')

replace_ocr(89, 0, r'''\begin{center}\footnotesize
\begin{tabular}{p{.22\linewidth}p{.30\linewidth}p{.34\linewidth}}
\hline
Strategy & Description & Expected excess return\\\hline
Cash bond purchase (bullet) & Extend duration with longer-dated bonds & Price appreciation as yield to maturity falls\\
Receive-fixed swap & Fixed-rate receiver on an interest-rate swap & Swap mark-to-market gain; carry (fixed minus floating rate)\\
Long futures position & Buy contract for forward bond delivery & Futures mark-to-market gain, less margin cost\\\hline
\end{tabular}
\end{center}''')

replace_ocr(96, 0, r'''\textbf{Strategies for an expected increase in yield-curve volatility (long volatility).}
\begin{center}\footnotesize
\begin{tabular}{p{.22\linewidth}p{.30\linewidth}p{.30\linewidth}}
\hline
Yield expectation & Strategy & Portfolio impact\\\hline
Decrease & Long bond call option & Increase duration and convexity\\
Increase & Long bond put option & Decrease duration and convexity\\
Decrease & Long receiver swaption & Increase duration and convexity\\
Increase & Long payer swaption & Decrease duration and convexity\\
Decrease & Long call option on bond future & Increase duration and convexity\\
Increase & Long put option on bond future & Decrease duration and convexity\\\hline
\end{tabular}
\end{center}''')

replace_ocr(101, 1, r'''\begin{center}\scriptsize
\begin{tabular}{p{.18\linewidth}p{.20\linewidth}p{.23\linewidth}p{.22\linewidth}}
\hline
Strategy & Purchase & Sell / borrow & Expected unhedged return\\\hline
Receive-fixed / pay-fixed & High-yielding fixed-income asset & Lower-yield fixed-rate loan & Carry (higher minus lower yield) if uncovered interest parity fails\\
Receive-fixed / pay-floating & High-yielding fixed-rate asset & Short-term lower-yield floating-rate loan rolled over to maturity & Carry plus long-versus-short rate differential for the lower-yield currency\\
Receive-floating / pay-fixed & High-yield floating-rate asset & Lower-yield fixed-rate loan & Higher floating yield minus lower fixed yield\\
Receive-floating / pay-floating & High-yield floating-rate asset & Short-term lower-yield floating-rate loan rolled over to maturity & Higher minus lower floating yield\\\hline
\end{tabular}
\end{center}''')

replace_ocr(103, 0, r'''\begin{center}\small
\begin{tabular}{lrrrr}
\hline
Scenario & A: price change & A: value change & B: price change & B: value change\\\hline
Bear steepening & -2.407\% & (\$1,203,437) & -3.518\% & (\$1,759,216)\\
Bull flattening & 2.473\% & \$1,236,563 & 3.891\% & \$1,945,628\\\hline
\end{tabular}
\end{center}
The portfolios have similar duration and respond similarly to parallel yield-curve shifts, apart from convexity differences, but react quite differently to changes in the curve's slope.''')

replace_ocr(103, 1, r'''A US-based manager plans to invest in Australian-dollar zero-coupon bonds. Over the next year the manager expects the Australian zero-coupon yield curve to shift down 60 bps in parallel and AUD to appreciate 0.25\% against USD. The manager compares bullet and barbell portfolios:
\begin{center}\small
\begin{tabular}{p{.52\linewidth}rr}
\hline
Statistic & Bullet & Barbell\\\hline
Investment horizon (years) & 1.0 & 1.0\\
Average portfolio bond price today & 98.00 & 98.00\\
Average bond price in one year, stable curve & 99.75 & 100.00\\
Expected effective duration in one year & 3.95 & 3.95\\
Expected convexity in one year & 19.50 & 34.00\\
Expected AUD yield change & -0.60\% & -0.60\%\\
Expected AUD appreciation against USD & +0.25\% & +0.25\%\\\hline
\end{tabular}
\end{center}''')

replace_ocr(103, 2, r'''Neither zero-coupon portfolio has coupon income. The rolldown returns, assuming no shift in the yield curve, are \((99.75-98.00)/98.00=1.7857\%\) for the bullet and \((100.00-98.00)/98.00=2.0408\%\) for the barbell. For a 60 bp downward parallel shift, duration and convexity imply price effects of \(-3.95(-0.0060)+\tfrac12(19.5)(-0.0060)^2=2.4051\%\) and \(-3.95(-0.0060)+\tfrac12(34.0)(-0.0060)^2=2.4312\%\), respectively. Add the expected 0.25\% AUD appreciation to convert the foreign-currency returns to USD returns.''')

p.write_text(s)
print('Updated Pathway source pages 1–103 and graphicspath')
