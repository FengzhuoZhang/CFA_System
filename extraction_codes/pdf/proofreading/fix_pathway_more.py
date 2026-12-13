from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
import re

p = ROOT / 'extracted_files' / 'Pathway-Portfolio Management 笔记.tex'
s = p.read_text()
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
    m = re.match(r'(?:\n\{\\small\\noindent [^\n]*\\par\})+', seg[a:])
    if not m:
        raise RuntimeError(f'No OCR lines on page {page}, block {occurrence}')
    b = a + len(m.group())
    seg = seg[:a] + '\n' + replacement + seg[b:]
    s = s[:page_start] + seg + s[page_end:]

replace_ocr(107, 1, r'''\textbf{Credit spread measures.} Fixed-rate bonds use yield spread, government spread (G-spread), interpolated swap spread (I-spread), asset swap spread (ASW), zero-volatility spread (Z-spread), credit default swap basis, and option-adjusted spread (OAS). Floating-rate notes use quoted margin (QM), discount margin (DM), and zero-discount margin (Z-DM).''')

replace_ocr(113, 0, r'''A European portfolio manager has the following two bonds and must calculate portfolio OAS:
\begin{center}\small
\begin{tabular}{lrrrr}
\hline
Issuer & Face value & Price* & Accrued interest* & OAS (bps/year)\\\hline
Company A & €100,000,000 & 95 & 1.5 & 125\\
Company B & €200,000,000 & 97 & 2.0 & 150\\\hline
\end{tabular}
\end{center}
\noindent *Per 100 of par value. Full market values are €96,500,000 for A and €198,000,000 for B; the total is €294,500,000. Thus \(w_A=32.8\%\), \(w_B=67.2\%\), and portfolio OAS is \((0.328)(125)+(0.672)(150)=142\) bps per year.''')

replace_ocr(113, 2, r'''\textbf{Comparison of spread measures.}
\begin{center}\footnotesize
\begin{tabular}{p{.18\linewidth}p{.31\linewidth}p{.31\linewidth}}
\hline
Measure & A & B\\\hline
Yield spread & Risky-bond YTM & Treasury YTM (possibly maturity-mismatched)\\
G-spread & Risky-bond YTM & Maturity-matched Treasury YTM\\
I-spread & Risky-bond YTM & Swap rate\\
ASW & Risky-bond coupon rate & Swap rate\\
Z-spread & New zero curve & Old zero curve\\
CDS basis & Z-spread & CDS spread\\
OAS & New option-adjusted tree & Old tree\\\hline
\end{tabular}
\end{center}
Yield, G-, I-, ASW, Z-spread, and CDS-basis measures do not remove embedded-option risk. OAS uses a valuation tree to remove that risk and is the most appropriate credit-risk spread for bonds with embedded options.''')

replace_ocr(114, 0, r'''\begin{center}\scriptsize
\begin{tabular}{p{.15\linewidth}p{.35\linewidth}p{.35\linewidth}}
\hline
Measure & Advantage & Limitation\\\hline
Yield spread & Easy to calculate and observe & Maturity mismatch, curve-slope bias, and inconsistency over time\\
G-spread & Transparent comparison with maturity-matched risk-free government bond & Affected by changes in government-bond demand\\
I-spread & Market reference rate measure used for hedging or carry trades & Point estimate of term structure; option-free bonds only\\
ASW & Tradable spread converting a bond coupon to MRR plus spread & Tradable spread, not cash-flow spread; option-free bonds only\\
Z-spread & Captures government or swap zero-rate term structure & More complex; option-free bonds only\\
CDS basis & Difference between Z-spread and interpolated CDS spread & Tradable spread, not cash-flow spread; option-free bonds only\\
OAS & Generalized comparison of option-free and option-embedded bonds & Complex volatility and prepayment assumptions; embedded-option bonds may not earn OAS over time\\\hline
\end{tabular}
\end{center}''')

replace_ocr(123, 0, r'''\begin{center}\footnotesize
\begin{tabular}{p{.21\linewidth}p{.30\linewidth}p{.30\linewidth}}
\hline
Ratio & Advantage & Disadvantage\\\hline
EBITDA / total assets & Combines operating income with non-cash expense & Ignores capital expenditures and working-capital changes\\
Debt / capital & Direct measure of reliance on debt financing & More relevant for investment-grade than high-yield issuers\\
EBITDA / interest expense & Measures ability to meet debt payments & Volatile for firms with highly variable cash flow\\\hline
\end{tabular}
\end{center}''')

replace_ocr(128, 0, r'''\begin{center}\footnotesize
\begin{tabular}{p{.13\linewidth}p{.38\linewidth}p{.35\linewidth}}
\hline
Factor & Rationale & Measure used\\\hline
Carry & Expected return measure if probability of default or aggregate risk premium is unchanged & OAS\\
Defensive & Low-risk assets may deliver higher risk-adjusted returns & Market-based leverage, gross profitability, low duration\\
Momentum & Bonds with higher recent returns tend to outperform & Trailing six-month excess bond and equity returns\\
Value & Low market value relative to fundamental value implies greater prospective return & Bond spread less a default-probability measure incorporating rating, duration, and excess-return volatility\\\hline
\end{tabular}
\end{center}''')

replace_ocr(131, 2, r'''\begin{center}\footnotesize
\begin{tabular}{p{.20\linewidth}p{.30\linewidth}p{.36\linewidth}}
\hline
Instrument & Description & Targeted return\\\hline
Single-name CDS & CDS on one borrower (reference entity) & Protection buyer, short credit risk, gains if its spread widens or a credit event occurs; seller loses\\
Index-based CDS & CDS on a group of borrowers & Buyer gains if index-member spreads widen or a credit event occurs; seller loses\\\hline
\end{tabular}
\end{center}''')

replace_ocr(139, 0, r'''\textbf{Cash-based credit-strategy example.} An active manager expects an economic slowdown that will hurt lower-rated issuers most. Compare an equally weighted four-rating index with a tactical portfolio long A and Baa bonds and short Ba and B bonds:
\begin{center}\small
\begin{tabular}{lrrr}
\hline
Rating & Current OAS & Expected loss (POD $\times$ LGD) & Effective spread duration\\\hline
A & 1.05\% & 0.06\% & 5.5\\
Baa & 1.35\% & 0.30\% & 6.0\\
Ba & 2.45\% & 0.60\% & 4.5\\
B & 3.50\% & 3.00\% & 4.0\\\hline
\end{tabular}
\end{center}
Calculate excess spread (1) with unchanged spreads, and (2) with OAS and expected loss rising 50\% for investment grade and doubling for high yield.''')

replace_ocr(140, 0, r'''\textbf{Solution 1: no spread change.} Expected excess spread is initial OAS less expected loss:
\begin{center}\small
\begin{tabular}{lrrr}
\hline
Rating & Current OAS & Expected loss & Excess spread\\\hline
A & 1.05\% & 0.06\% & 0.99\%\\
Baa & 1.35\% & 0.30\% & 1.05\%\\
Ba & 2.45\% & 0.60\% & 1.85\%\\
B & 3.50\% & 3.00\% & 0.50\%\\\hline
\end{tabular}
\end{center}
Equally weighted index: \((0.99+1.05+1.85+0.50)\%/4=1.10\%\). Tactical portfolio: \((0.99+1.05)\%/2-(1.85+0.50)\%/2=-0.16\%\).''')

replace_ocr(140, 1, r'''\textbf{Solution 2: economic downturn.} Excess spread is \(\mathrm{OAS}_0-\mathrm{EffSpreadDur}\,\Delta\mathrm{OAS}-\mathrm{new\ expected\ loss}\):
\begin{center}\scriptsize
\resizebox{\linewidth}{!}{\begin{tabular}{lrrrrrr}
\hline
Rating & Current OAS & $\Delta$OAS & EffSpreadDur & Original loss & New loss & Excess spread\\\hline
A & 1.05\% & 0.525\% & 5.5 & 0.06\% & 0.09\% & -1.928\%\\
Baa & 1.35\% & 0.675\% & 6.0 & 0.30\% & 0.45\% & -3.150\%\\
Ba & 2.45\% & 2.450\% & 4.5 & 0.60\% & 1.20\% & -9.775\%\\
B & 3.50\% & 3.500\% & 4.0 & 3.00\% & 6.00\% & -16.50\%\\\hline
\end{tabular}}
\end{center}
The equally weighted index excess spread is \((-1.928-3.150-9.775-16.500)\%/4=-7.84\%\). The tactical portfolio excess spread is \((-1.928-3.150)\%/2-(-9.775-16.500)\%/2=10.6\%\).''')

replace_ocr(140, 2, r'''\textbf{Derivative-based credit-strategy example.} An active manager expects an economic slowdown and combines investment-grade and high-yield CDX contracts:
\begin{center}\small
\begin{tabular}{lrrr}
\hline
CDS contract & Tenor & CDS spread & Effective spread duration\\\hline
CDX IG Index & 5 years & 120 bps & 4.67\\
CDX HY Index & 5 years & 300 bps & 4.65\\\hline
\end{tabular}
\end{center}
Each contract has \$10 million notional and annual premiums. One-year-ahead spread durations are 3.78 (IG) and 3.76 (HY). Determine the long/short strategy and one-year return with unchanged spreads, then with IG spreads up 50\% and HY spreads doubled.''')

replace_ocr(144, 0, r'''\begin{center}\scriptsize
\begin{tabular}{p{.17\linewidth}p{.22\linewidth}p{.21\linewidth}p{.25\linewidth}}
\hline
Instrument & Description & Exposure & Portfolio application\\\hline
Collateralized debt obligations (CDOs) & Fixed-income securities backed by diversified debt obligations & Redistribute debt cash flows across the rating spectrum & Tailored debt-exposure profiles unavailable in cash bonds\\
Collateralized loan obligations (CLOs) & Fixed-income securities backed by diversified floating-rate leveraged loans & Redistribute loan cash flows across the rating spectrum & Tailored loan and interest-rate exposure profiles unavailable in cash bonds\\\hline
\end{tabular}
\end{center}''')

replace_ocr(144, 1, r'''\begin{center}\scriptsize
\begin{tabular}{p{.17\linewidth}p{.22\linewidth}p{.21\linewidth}p{.25\linewidth}}
\hline
Instrument & Description & Exposure & Portfolio application\\\hline
Mortgage-backed securities (MBS) & Bonds backed by commercial or residential mortgage loans & Exposure to real-estate cash flows & Exposure to real estate and prepayment/extension volatility unavailable in cash bonds\\
Asset-backed securities (ABS) & Bonds backed by credit-card, auto, and other loans & Exposure to consumer-loan cash flows & Exposure to consumer loans and volatility unavailable in cash bonds\\
Covered bonds & Senior debt backed by commercial/residential mortgages or public-sector assets & Real-estate cash flows with recourse to issuer & Exposure to consumer loans and real-estate/public-sector cash flows unavailable in cash bonds\\\hline
\end{tabular}
\end{center}''')

replace_ocr(149, 0, r'''\begin{center}\scriptsize
\begin{tabular}{p{.15\linewidth}p{.23\linewidth}p{.21\linewidth}p{.23\linewidth}}
\hline
Method & Description & Advantage & Disadvantage\\\hline
Parametric & Uses expected value and standard deviation of risk factors under a normal-distribution assumption & Simple and transparent & Poor for non-normal returns or option-based portfolios\\
Historical simulation & Prices the portfolio using historical parameters and ranks outcomes & Actual results; accommodates options without an assumed probability distribution & Depends strongly on historical period and repeated market patterns\\
Monte Carlo & Generates random outcomes from portfolio measures and sensitivities & Probability-distribution scenarios; accommodates options & Depends heavily on model assumptions; less transparent\\\hline
\end{tabular}
\end{center}
Hypothetical scenario analysis can supplement these methods by testing vulnerability to specified portfolio-parameter changes.''')

replace_ocr(156, 0, r'''\begin{center}\footnotesize
\begin{tabular}{p{.20\linewidth}p{.67\linewidth}}
\hline
Benchmark & Typical manager or use\\\hline
Decision price & Quantitative portfolio managers\\
Previous close & Quantitative portfolio managers\\
Opening price & Fundamental managers seeking to minimize trading cost\\
Arrival price & Managers seeking short-term alpha or lower trading cost\\
VWAP & Passive funds that want to participate with volume patterns\\
TWAP & Passive funds that want to exclude potential trade outliers\\
Closing price & Funds valued at the day's close, seeking to minimize tracking error\\
Price target & Managers seeking short-term alpha\\\hline
\end{tabular}
\end{center}''')

replace_ocr(162, 0, r'''\begin{center}\small
\begin{tabular}{lrrr}
\hline
Execution algorithm & Order size & Market & Urgency\\\hline
Scheduled algorithms & Small & Liquid & Less\\
Liquidity-seeking & Large & Less liquid & Higher\\
Arrival-price algorithms & Small & Liquid & Aggressive\\
Dark strategies & Large & Illiquid & Less\\
Smart order routers (SORs) & Small & Any & N/A\\\hline
\end{tabular}
\end{center}''')

replace_ocr(170, 0, r'''\begin{center}\small
\begin{tabular}{lll}
\hline
Time to cash & Liquidity classification & Budget (portfolio share)\\\hline
Less than 1 week & Highly liquid & At least 5\%\\
Less than 1 quarter & Liquid & At least 25\%\\
Less than 1 year & Semi-liquid & At least 40\%\\
More than 1 year & Illiquid & Up to 40\%\\\hline
\end{tabular}
\end{center}''')

replace_ocr(170, 1, r'''\begin{center}\scriptsize
\resizebox{\linewidth}{!}{\begin{tabular}{lrrlrrrr}
\hline
Asset class & Class allocation & Investment allocation & Vehicle & Highly liquid & Liquid & Semi-liquid & Illiquid\\\hline
Fixed income & 12\% & 4\% & Separate account & 100\% & 0\% & 0\% & 0\%\\
 & & 6\% & Commingled fund & 100\% & 0\% & 0\% & 0\%\\
 & & 2\% & Futures & 100\% & 0\% & 0\% & 0\%\\
Domestic equity & 20\% & 9\% & Commingled fund & 0\% & 50\% & 50\% & 0\%\\
 & & 9\% & Separate account & 0\% & 100\% & 0\% & 0\%\\
 & & 2\% & ETF & 100\% & 0\% & 0\% & 0\%\\\hline
\end{tabular}}
\end{center}''')

p.write_text(s)
print('Updated Pathway source pages 107–170')
