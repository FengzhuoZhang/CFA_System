"""Visual line-proof corrections for remaining Pathway screenshot OCR.

Run after fix_pathway.py, fix_pathway_more.py, and fix_pathway_other_tables.py.
Every replacement is scoped to one page and one text-bearing screenshot block.
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
TEX = ROOT / 'extracted_files/Pathway-Portfolio Management 笔记.tex'
text = TEX.read_text(encoding='utf-8')
marker = r'\medskip\noindent\textit{Embedded material from the original page:}\par'


def replace_raw(page, occurrence, replacement):
    global text
    a = text.index(r'\section*{Original page ' + str(page) + '}')
    b = text.find(r'\clearpage', a)
    if b < 0:
        b = len(text)
    seg = text[a:b]
    pos = -1
    for _ in range(occurrence + 1):
        try:
            pos = seg.index(marker, pos + 1)
        except ValueError:
            if replacement is None:
                return
            raise
    start = pos + len(marker)
    m = re.match(r'(?:\n\{\\small\\noindent [^\n]*\\par\})+', seg[start:])
    if not m:
        return  # Already structured by this script or a later scoped correction.
    end = start + len(m.group())
    if replacement is None:
        seg = seg[:pos] + seg[end + 1:]
    else:
        seg = seg[:start] + '\n' + replacement + seg[end:]
    text = text[:a] + seg + text[b:]


def replace_on_page(page, old, new):
    global text
    a = text.index(r'\section*{Original page ' + str(page) + '}')
    b = text.find(r'\clearpage', a)
    if b < 0:
        b = len(text)
    seg = text[a:b]
    if old in seg:
        seg = seg.replace(old, new, 1)
    elif new in seg:
        return
    else:
        raise RuntimeError(f'Page {page}: neither correction variant found: {old}')
    text = text[:a] + seg + text[b:]


def insert_before_on_page(page, anchor, insertion):
    global text
    a = text.index(r'\section*{Original page ' + str(page) + '}')
    b = text.find(r'\clearpage', a)
    if b < 0:
        b = len(text)
    seg = text[a:b]
    if insertion in seg:
        return
    if anchor not in seg:
        raise RuntimeError(f'Page {page}: insertion anchor not found')
    seg = seg.replace(anchor, insertion + anchor, 1)
    text = text[:a] + seg + text[b:]


replace_raw(30, 0, r'''\[
r_t=\alpha+\sum_{s=1}^{m}\beta^s R_t^s+\varepsilon_t,
\qquad R_p=a+b_1\mathrm{SCG}+b_2\mathrm{LCG}+b_3\mathrm{SCV}+b_4\mathrm{LCV}+\varepsilon.
\]
Here \(r_t\) is the fund return in the period ending at time \(t\); \(R_t^s\) is the return of style index \(s\) in the same period; \(\beta^s\) is the fund's exposure to style \(s\), with \(\sum_{s=1}^{m}\beta^s=1\) and \(\beta^s>0\) for a long-only portfolio. \(\alpha\) is a constant often interpreted as value added by the fund manager. \(\varepsilon_t\) is the residual return unexplained by the styles used in the analysis.''')

replace_raw(30, 1, r'''\begin{center}\footnotesize
\begin{tabular}{p{.16\linewidth}p{.35\linewidth}p{.35\linewidth}}
\hline
 & HBSA & RBSA\\\hline
Benefits & More accurate because it uses actual portfolio holdings; assesses each individual holding's contribution to style. & No requirement on holding details; simple and easy to apply.\\
Drawbacks & Requires all holding positions and style attributes of each [source line is cropped]; limited derivatives data reduce efficiency when derivatives are used; different systems use different definitions of style. & Data flaws in the application design reduce accuracy; output constraints can limit detection of extreme styles.\\\hline
\end{tabular}
\end{center}''')

replace_raw(31, 0, r'''\[
R_A=\sum_{i=1}^{N}\Delta w_i R_i.
\]
Here \(R_i\) is the return on security \(i\). The active weight \(\Delta w_i\) is the difference between the portfolio weight \(w_{P,i}\) and benchmark weight \(w_{B,i}\).''')

replace_raw(31, 1, r'''\[
R_A=\sum_k(\beta_{P,k}-\beta_{B,k})F_k+(\alpha+\varepsilon).
\]
\(\beta_{P,k}\) is the portfolio's sensitivity to rewarded factor \(k\); \(\beta_{B,k}\) is the benchmark's sensitivity to that factor; and \(F_k\) is its return. The alpha \(\alpha\) is active return attributable to the manager's specific skills or strategies. \(\varepsilon\) is idiosyncratic return, also called noise or luck. The annotations identify factor exposures as long-term strategic positions, alpha as short-term strategic adjustments, and epsilon as luck.''')

# Page 33's first structured OCR block already transcribes the complete formula and
# all four weight/active-share tables from this second screenshot. Remove the
# duplicate, malformed raw OCR of the second screenshot.
replace_raw(33, 1, None)

replace_raw(34, 0, r'''\[
\sigma_{R_A}=\sqrt{\sigma^2_{\sum_k(\beta_{P,k}-\beta_{B,k})F_k}+\sigma^2_{\alpha+\varepsilon}}
=\sqrt{\sigma^2_{\sum_k(\beta_{P,k}-\beta_{B,k})F_k}+\sigma^2_{\varepsilon}}.
\]''')

replace_raw(34, 1, r'''\[
R_A=\sum_k(\beta_{P,k}-\beta_{B,k})F_k+(\alpha+\varepsilon).
\]''')

replace_raw(38, 0, r'''\[
V_p=\sum_{i=1}^{n}\sum_{j=1}^{n}x_i x_j C_{ij},
\qquad CV_i=\sum_{j=1}^{n}x_i x_j C_{ij}=x_i C_{ip}.
\]
\(V_p\) is total portfolio variance; \(CV_i\) is asset \(i\)'s contribution to it; \(x_i\) is asset \(i\)'s portfolio weight; \(C_{ij}\) is covariance between assets \(i\) and \(j\); and \(C_{ip}\) is covariance between asset \(i\) and the portfolio. The Chinese annotations say this is the portfolio-variance formula from CFA Level I, split into each asset's contribution; dividing that contribution by the asset's weight yields its covariance with the portfolio.''')

replace_raw(38, 1, r'''\textbf{Example 1: Weights of Portfolio. Absolute risk attribution.}
\begin{center}\scriptsize
\resizebox{\linewidth}{!}{\begin{tabular}{lrrrrrrr}
\hline
 & Portfolio weight & Standard deviation & Corr. A & Corr. B & Corr. C & Variance contribution & Percent of variance\\\hline
Asset A & 40\% & 20\% & 1 & 0.40 & 0.20 & 0.008416 & 59.22\%\\
Asset B & 50\% & 12\% & 0.40 & 1 & 0.20 & 0.005592 & 39.35\%\\
Asset C & 10\% & 6\% & 0.20 & 0.20 & 1 & 0.000204 & 1.44\%\\
Portfolio & 100\% & 11.92\% & 0.88 & 0.78 & 0.20 & 0.014212 & 100\%\\\hline
\end{tabular}}
\end{center}
Asset A, allocated 40\%, accounts for nearly 60\% of portfolio variance. This is unsurprising because its correlation with the portfolio is 0.88. The annotations show that the portfolio standard deviation is the square root of its variance, that the variance contributions of A, B, and C sum to portfolio variance, and that each percentage is its variance contribution divided by total variance. They use \(\operatorname{Cov}(A,P)=\sigma_A\sigma_P\rho_{A,P}\) to infer the 0.88 correlation.''')

replace_raw(38, 2, r'''\textbf{Example 2: Coefficient of Factor Model.} BM runs a portfolio using a two-factor model; its standard deviation is 3.51\%.
\begin{center}\small
\begin{tabular}{lrrr}
\hline
Factor & Coefficient & Variance/covariance with Size & Variance/covariance with Liquidity\\\hline
Size & 0.793 & 0.00156 & 0.00036\\
Liquidity & -0.274 & 0.00036 & 0.00046\\\hline
\end{tabular}
\end{center}
The annotations write \(R_p=\alpha+\beta_{\rm Size}F_{\rm Size}+\beta_{\rm Liquidity}F_{\rm Liquidity}\), treating the two betas like portfolio weights. Total variance is \(3.51\%^2\). Compute each factor's variance contribution using its squared beta times its variance plus the cross-beta covariance term, then divide by total variance: Size contributes 73.3\% and Liquidity contributes -3.5\%. Contributions need not sum to 100\% because the two-factor model does not explain all portfolio risk. A negative contribution indicates that Liquidity reduces total risk.''')

replace_raw(39, 0, r'''\[
AV_p=\sum_{i=1}^{n}\sum_{j=1}^{n}(x_i-b_i)(x_j-b_j)RC_{ij},
\qquad CAV_i=(x_i-b_i)RC_{ip}.
\]
\(AV_p\) is the variance of portfolio active return; \(CAV_i\) is asset \(i\)'s contribution to active variance; \(x_i\) and \(b_i\) are its portfolio and benchmark weights; \(RC_{ij}\) is covariance of relative returns of assets \(i\) and \(j\); and \(RC_{ip}\) is covariance of relative returns of asset \(i\) and the portfolio. The annotations replace absolute weights with active weights and absolute-return covariances with relative-return covariances.''')

replace_raw(39, 1, r'''\textbf{Relative risk attribution example.}
\begin{center}\scriptsize
\resizebox{\linewidth}{!}{\begin{tabular}{lrrrrrrrr}
\hline
 & Benchmark weight & Portfolio weight & Standard deviation & Active risk & Corr. Index A & Corr. Index B & Corr. Cash & Active-variance attribution\\\hline
Index A & 50\% & 40\% & 16\% & 5.0\% & 1.00 & -1.00 & -0.69 & 14.3\%\\
Index B & 50\% & 40\% & 10\% & 5.0\% & -1.00 & 1.00 & 0.69 & -14.3\%\\
Cash & 0\% & 20\% & 0.5\% & 12.0\% & -0.69 & 0.69 & 1.00 & 100\%\\
Total & 100\% & 100\% & & 2.4\% & -0.69 & 0.69 & 1.00 & 100\%\\\hline
\end{tabular}}
\end{center}''')

replace_raw(20, 0, r'''Do fluctuations in yield relate to style-factor returns? The analyst examines contemporaneous and lagged relationships with two regressions of current-month and next-month factor returns, respectively, on normalized long-term bond yield:
\[
f_{i,t}=\beta_{i,0}+\beta_{i,1}\,\text{Normalized yield}_t+\varepsilon_{i,t},\qquad
f_{i,t+1}=\beta_{i,0}+\beta_{i,1}\,\text{Normalized yield}_t+\varepsilon_{i,t}.
\]
Here \(f_{i,t}\) is style-factor \(i\)'s return at time \(t\), and \(f_{i,t+1}\) is its subsequent month's return.''')

replace_raw(55, 0, r'''\[
\text{Convexity}=\frac{\text{Macaulay duration}^2+\text{Macaulay duration}+\text{Dispersion}}{(1+\text{cash flow yield})^2}.
\]''')

replace_raw(55, 1, r'''\[
\text{Convexity}=\frac{\text{Macaulay duration}^2+\text{Macaulay duration}+\text{[cropped at right edge]}}{(1+\text{cash flow yield})^2}.
\]''')

replace_raw(65, 0, r'''\[
N_f=\frac{\operatorname{BPV}_{L}-\operatorname{BPV}_{A}}{\operatorname{BPV}_{\rm futures}},
\qquad \operatorname{BPV}_{\rm futures}=\frac{\operatorname{BPV}_{\rm CTD}}{\operatorname{CF}_{\rm CTD}}.
\]''')

replace_raw(66, 0, r'''BM's debt liabilities have market value \$330,224,185, modified duration 7.23, and BPV \$238,752. The current asset portfolio has market value \$332,216,004, modified duration 7.42, and BPV \$246,504. Each futures contract has BPV \$65.11. Because \(\operatorname{BPV}_{A}>\operatorname{BPV}_{L}\), BM shorts futures:
\[
N_f=\frac{238{,}752-246{,}504}{65.11}=-119.06.
\]
Thus BM shorts 119 contracts to close the duration gap.''')

replace_raw(66, 1, r'''\[
\operatorname{BPV}_{A}+\operatorname{NP}\times\frac{\operatorname{BPV}_{\rm SWAP}}{100}=\operatorname{BPV}_{L}.
\]''')

replace_raw(69, 0, r'''\textbf{Solutions for Question A.} \(\operatorname{BPV}_{L}=1{,}321\text{ million}\times9.2\times0.0001=1.215\text{ million}\), while \(\operatorname{BPV}_{A}=1{,}032\text{ million}\times20\%\times25.6\times0.0001=0.528\text{ million}\). From \(\operatorname{BPV}_{A}+\operatorname{NP}(\operatorname{BPV}_{\rm swap}/100)=\operatorname{BPV}_{L}\),
\[
\operatorname{NP}=\frac{1.215-0.528}{0.1751/100}=392.347\text{ million}.
\]
A 100\% hedge uses a receive-fixed interest-rate swap with about USD 392 million notional. A 75\% hedge uses about \$294 million \((\$392\times0.75)\).''')

replace_raw(69, 1, r'''\textbf{Solutions for Question B.} BM expects the future rate to be below 3.80\%, consistent with concern about lower corporate-bond yields.
\begin{center}\scriptsize
\begin{tabular}{lrrr}
\hline
Rate range & Swap & Swaption & Swaption collar\\\hline
\(r\leq3.6\%\) & \(3.8\%-r\) & \(3.6\%-r-1.45\%\) & \(3.6\%-r\)\\
\(3.6\%<r\leq3.8\%\) & \(3.8\%-r\) & \(-1.45\%\) & 0\\
\(3.8\%<r\leq4.25\%\) & \(3.8\%-r\) (loss) & \(-1.45\%\) & 0\\
\(4.25\%<r\leq5.7\%\) & \(3.8\%-r\) (loss) & \(-1.45\%\) & \(4.25\%-r\) (loss)\\
\(r>5.7\%\) & \(3.8\%-r\) (loss) & \(-1.45\%\) & \(4.25\%-r\) (loss)\\\hline
\end{tabular}
\end{center}''')

replace_raw(71, 0, r'''\[
\operatorname{BPV}_{A}\Delta\operatorname{yield}_{A}
+\operatorname{BPV}_{\rm hedge}\Delta\operatorname{yield}_{\rm hedge}
\approx\operatorname{BPV}_{L}\Delta\operatorname{yield}_{L}.
\]''')

replace_raw(100, 2, r'''\textbf{Currency-return example.}
\[
R_{\rm FC,2y}=\frac{\$100{,}000{,}000}{\$95{,}656{,}000}-1=4.54\%,\quad
R_{\rm FC,annualized}=(1+4.54\%)^{0.5}-1=2.245\%.
\]
\[
(DC/FC)_0=1/1.1218,\quad (DC/FC)_2=1/1.1870,\quad
R_{\rm FX,2y}=\frac{1/1.1870}{1/1.1218}-1=-5.49\%,\quad
R_{\rm FX,annualized}=(1-5.49\%)^{0.5}-1=-2.785\%.
\]
\(R_{\rm DC,annualized}=(1+2.245\%)(1-2.785\%)-1=-0.60\%\). If fully hedged, the expected annualized EUR return on the two-year US Treasury zero-coupon bond is also \((\text{€}84{,}245{,}998/\text{€}85{,}270{,}102)^{0.5}-1=-0.60\%\).''')

replace_raw(109, 1, r'''The bank bond's yield spread is \(2.68\%-1.39\%=1.29\%\), using the nearest on-the-run government bond. Interpolating a maturity-matched government yield gives
\[
r_8=w_7r_7+w_{10}r_{10}=(66.7\%)(1.39\%)+(33.3\%)(1.66\%)=1.48\%,
\]
where \(w_7=(10-8)/(10-7)=66.7\%\), \(w_{10}=1-w_7=33.3\%\), and \(7w_7+10w_{10}=8\). The G-spread is \(2.68\%-1.48\%=1.20\%\).''')

replace_raw(109, 2, r'''If the yield spread (1.29\%) and seven-year government yield (1.39\%) are unchanged, the yield-spread measure predicts no bank-bond price change. Under the G-spread measure, the 15 bp rise in the ten-year government yield gives
\[
r_8=(66.7\%)(1.39\%)+(33.3\%)(1.81\%)=1.53\%.
\]
The bank bond yield rises 0.05\% to 2.73\% \((1.53\%+1.20\%)\), implying a price change of \(-\operatorname{ModDur}\Delta y=-7.1(0.05\%)=-0.355\%\). The G-spread better captures this case because it incorporates the interest-rate term structure.''')

replace_raw(111, 2, r'''\[
PV=\frac{PMT}{(1+z_1+Z)^1}+\frac{PMT}{(1+z_2+Z)^2}
+\cdots+\frac{PMT+FV}{(1+z_N+Z)^N}.
\]''')

replace_raw(125, 2, r'''\textbf{Solution 1.} The A-rated bond's expected excess return is \(1\%\times1-5\times0-0.27\%\times60\%\times1=0.84\%\). The B-rated bond's is \(3.5\%\times1-7\times0-3.19\%\times60\%\times1=1.59\%\). Thus the B-rated bond appears to compensate for its extra risk.\par
\textbf{Solution 2.} Recalculate for \(\Delta\)spread of 10 bps on A and 35 bps on B. The A-rated bond's expected excess return is \(1\%\times1-5\times0.1\%-0.27\%\times60\%\times1=0.34\%\). The B-rated bond's is \(3.5\%\times1-7\times0.35\%-3.19\%\times60\%\times1=-0.86\%\). The A-rated bond is more attractive.''')

replace_raw(137, 1, r'''\textbf{Solution, steps 1--3.} The five-year bond credit spread is \(1.00\%-0.50\%=0.50\%\); the ten-year spread is 0.50\%; and the 15-year spread is 0.85\%. For a six-month holding period, the ten-year and 15-year bonds produce:
\begin{center}\scriptsize
\begin{tabular}{lrrrrr}
\hline
Tenor & Bond coupon & Benchmark coupon & Total coupon & Benchmark-yield coupon & Credit-spread coupon\\\hline
10 years & 1.35\% & 0.75\% & \$337,500 & \$187,500 & \$150,000\\
15 years & 2.00\% & 1.10\% & \$500,000 & \$275,000 & \$225,000\\\hline
\end{tabular}
\end{center}
Incremental coupon income is \((2.00\%-1.35\%)/2\times\$50\text{ million}=\$162{,}500\): \$87,500 comes from benchmark yields \((\$275{,}000-\$187{,}500)\), and \$75,000 from credit spreads \((\$225{,}000-\$150{,}000)\). In six months the ten- and 15-year positions become 9.5- and 14.5-year bonds. Estimate their yields and spreads by interpolation along the curves.''')

replace_raw(137, 2, r'''\textbf{Solution, interpolated yields and prices.}
\begin{center}\scriptsize
\begin{tabular}{lrrrr}
\hline
Tenor & Coupon & Bond yield & Benchmark yield & Yield spread\\\hline
5 years & 1.00\% & 1.00\% & 0.50\% & 0.50\%\\
10 years & 1.35\% & 1.25\% & 0.75\% & 0.50\%\\
15 years & 2.00\% & 1.95\% & 1.10\% & 0.85\%\\
9.5 years & 1.35\% & 1.225\% & 0.725\% & 0.50\%\\
14.5 years & 2.00\% & 1.88\% & 1.065\% & 0.815\%\\\hline
\end{tabular}
\end{center}
For the ten-year bond, initial price is 100.937 and six-month price is 101.118 \((FV=100,N=19,PMT=0.675,I/Y=0.6125)\). Price appreciation is \((101.118-100.937)/100.937\times\$50\text{ million}=\$89{,}660\), entirely attributable to benchmark-yield curve roll down because its spread curve is flat at 0.50\%. For the 15-year bond, initial price is 100.648 and six-month price is 101.517 \((FV=100,N=29,PMT=1,I/Y=0.94)\); appreciation is \((101.517-100.648)/100.648\times\$50\text{ million}=\$431{,}700\). The 0.07\% YTM decline is attributed equally to benchmark yield and credit spread, \$215,850 each. Incremental price-appreciation income is \$342,040 \((\$431{,}700-\$89{,}660)\), of which \$215,850 is due to credit spread. Total incremental roll-down return is \$504,540 \((\$342{,}040+\$162{,}500)\), including \$290,850 \((\$215{,}850+\$75{,}000)\) from credit-spread curve roll down.''')

replace_raw(138, 1, r'''\textbf{Solution, CDS roll down.} The investor sells ten-year CDS protection on the issuer to overweight its exposure, then terminates the position after one year. The sold protection pays coupon income if the issuer does not default and gains value if spreads fall. One year's fixed coupon is \(\text{€}10{,}000{,}000\times1\%=\text{€}100{,}000\). Under a static spread curve, interpolate the nine-year issuer spread:
\[
\operatorname{CDSspread}_{9y}=w_5\operatorname{CDSspread}_{5y}+w_{10}\operatorname{CDSspread}_{10y}
=20\%\times1.30\%+80\%\times1.75\%=1.66\%,
\]
where \(w_5=(10-9)/(10-5)=20\%\) and \(w_{10}=80\%\).''')

replace_raw(138, 2, r'''\textbf{Solution, CDS price change.} Approximate CDS price per unit of par as \(1+(\text{Fixed coupon}-\text{CDS spread})\operatorname{EffSpreadDur}_{\rm CDS}\). Today a ten-year CDS is \(1+(1\%-1.75\%)\times8.68=0.934\). One year later, the nine-year CDS is \(1+(1\%-1.66\%)\times7.91=0.947797\). The protection seller's price-appreciation gain is \((0.947797-0.934)\times\text{€}10{,}000{,}000=\text{€}128{,}940\). Total return is coupon plus appreciation, \(\text{€}100{,}000+\text{€}128{,}940=\text{€}228{,}940\).''')

replace_raw(141, 0, r'''\textbf{Solution to 3.} Anticipating a slowdown, the investor sells protection on the CDX IG Index and buys protection on the CDX HY Index. At current spreads, CDX IG price is \(1+(1\%-1.2\%)\times4.67=0.99066\); CDX HY price is \(1+(5\%-3\%)\times4.65=1.093\). With constant spreads after one year, prices become \(1+(1\%-1.2\%)\times3.78=0.99244\) and \(1+(5\%-3\%)\times3.76=1.0752\), respectively. Thus the IG position gains \$17,800 \((|0.99244-0.99066|\times\$10\text{ million})\) and the HY position gains \$178,000 \((|1.093-1.0752|\times\$10\text{ million})\). Net annual premium paid is \(\$10\text{ million}\times(5\%-1\%)=\$400{,}000\). One-year gain with constant spreads is \(\$17{,}800+\$178{,}000-\$400{,}000=-\$204{,}200\).''')

replace_raw(141, 1, r'''\textbf{Solution to 4.} With CDX IG spread rising to 1.80\% and CDX HY spread to 6.00\%, one-year prices are \(1+(1\%-1.8\%)\times3.78=0.96976\) and \(1+(5\%-6\%)\times3.76=0.9624\). The IG position loses \$209,000 \((|0.96976-0.99066|\times\$10\text{ million})\), while the short CDX HY position gains \$1,306,000 \((|1.093-0.9624|\times\$10\text{ million})\). Net premium paid remains \$400,000. One-year strategy gain is \(-\$209{,}000+\$1{,}306{,}000-\$400{,}000=\$697{,}000\).''')

replace_raw(60, 0, r'''A bond portfolio that immunizes one liability has \(MV_A\geq PV_L\), matches Macaulay duration to the liability horizon \((\operatorname{MacD}_A=\operatorname{Horizon}_L\Leftrightarrow\operatorname{MacD}_A=\operatorname{MacD}_L)\), and minimizes asset convexity so that \(C_A\to C_L\).''')

replace_raw(84, 0, r'''BM buys and holds a ten-year, 2.25\% semiannual coupon bond priced at £93.947 per £100 par, yielding 2.9535\%. Over six months, assume the YTM falls 50 bps on £100 million par. Coupon income is \(2.25\%/2\times\text{£}100\text{ million}=\text{£}1{,}125{,}000\). Price appreciation is £4,337,779. Initially, \(FV=100{,}000{,}000\), \(PMT=2{,}250{,}000/2\), \(N=20\), and \(I/Y=2.9535\%/2\), giving \(PV=93{,}947{,}067\). After six months, \(N=19\) and \(I/Y=2.4535\%/2\), giving \(PV=98{,}284{,}846\).''')

replace_raw(92, 0, r'''A fixed-income portfolio manager considers these Australian government bonds:
\begin{center}\small
\begin{tabular}{lrrrrr}
\hline
Tenor & Coupon & Yield & Price & Modified duration & Convexity\\\hline
2 years & 5.75\% & 0.28\% & 110.90 & 1.922 & 4.9\\
4.5 years & 3.25\% & 0.55\% & 111.98 & 4.241 & 22.1\\
9 years & 2.50\% & 1.10\% & 111.97 & 8.175 & 85.2\\\hline
\end{tabular}
\end{center}
She considers three long-only strategies over 12 months: a bullet invested only in 4.5-year bonds; a barbell invested equally in two- and nine-year bonds; and an equally weighted portfolio of all three maturities.''')

replace_raw(92, 1, r'''\textbf{Question 1.} If Australian government yields rise 50 bps, which portfolio has the smallest market-value decline: bullet (A), barbell (B), or equal weights (C)? \textbf{A is correct.} Use \(\%\Delta PV\approx-\operatorname{ModDur}\Delta y+\tfrac12 C(\Delta y)^2\). The bullet has \(D=4.241,C=22.1\); the barbell has \(D=(1.922+8.175)/2=5.049,C=(4.9+85.2)/2=45.05\); equal weights have \(D=(1.922+4.241+8.175)/3=4.779,C=(4.9+22.1+85.2)/3=37.4\). Their respective declines are 2.093\%, 2.468\%, and 2.343\% at \(\Delta y=0.005\).''')

replace_on_page(93, 'porttolio', 'portfolio')
replace_on_page(94, 'positior', 'position')
replace_on_page(98, 'ong duration', 'long duration')
replace_on_page(99, 'iong', 'long')

replace_raw(102, 1, r'''\begin{center}\small
\begin{tabular}{lrrrr}
\hline
Tenor & Coupon & Price & Modified duration & Convexity\\\hline
2 years & 0.25\% & 100 & 1.994 & 5.0\\
5 years & 0.875\% & 100 & 4.88 & 26.5\\
10 years & 2.00\% & 100 & 9.023 & 90.8\\\hline
\end{tabular}
\end{center}
Compare two \$50 million portfolios: A invests wholly in the five-year Treasury; B invests 58.94\% in the two-year and 41.06\% in the ten-year to match duration 4.88. Analyze immediate bear steepening (five- and ten-year yields rise 50 and 100 bps) and bull flattening (those yields fall 50 and 100 bps).''')

replace_raw(104, 0, r'''\[
E(R_1)=(1+1.7857\%+2.4051\%)(1+2.5\%)-1=4.4513\%,\qquad
E(R_2)=(1+2.0408\%+2.4312\%)(1+2.5\%)-1=4.7332\%.
\]
The barbell outperforms the bullet by about 28 bps: roll down contributes roughly 25.5 bps \((2.0408\%-1.7857\%)\), greater convexity just over 2.6 bps \((2.4312\%-2.4051\%)\), and currency exposure affects both equally. Longer-maturity zero-coupon bonds in the barbell appreciate more as they ride a stable yield curve over one year than the intermediate zeros in the bullet.''')

replace_raw(111, 1, r'''The eight-year swap rate is interpolated from the seven-year rate \((1.54\%=1.39\%+0.15\%)\) and ten-year rate \((1.86\%=1.66\%+0.20\%)\):
\[
r_{\rm swap,8y}=w_7r_{\rm swap,7y}+w_{10}r_{\rm swap,10y}
=(66.7\%)(1.54\%)+(33.3\%)(1.86\%)=1.647\%.
\]
The asset swap spread is the bank bond's original coupon less this rate, \(2.75\%-1.647\%=110.3\) bps. The I-spread is its current YTM less this rate, \(2.68\%-1.647\%=103.3\) bps. ASW estimates spread over MRR relative to the original coupon; I-spread estimates spread over MRR for a new par bond. Their difference largely reflects the outstanding bond's premium or discount.''')

replace_raw(115, 0, r'''An FRN issued at par pays three-month MRR plus 1.50\%; its quoted margin (QM) is 150 bps. If credit risk is unchanged, discount margin (DM) is also 150 bps. If an issuer upgrade lowers DM to 125 bps at reset, the FRN trades above par; its premium is the present value of future premium cash flows.
\begin{center}\small
\begin{tabular}{ll}
\hline
FRN price & QM versus DM\\\hline
Par & \(QM=DM\)\\
Discount & \(QM<DM\)\\
Premium & \(QM>DM\)\\\hline
\end{tabular}
\end{center}''')

replace_raw(116, 1, r'''\begin{center}\footnotesize
\begin{tabular}{p{.20\linewidth}p{.20\linewidth}p{.24\linewidth}p{.24\linewidth}}
\hline
Quoted margin (QM) & Discount margin (DM) & Zero-discount margin (Z-DM) & Zero-volatility spread (Z-spread)\\\hline
Floating-rate note & Floating-rate note & Floating-rate note & Fixed-rate bond\\
Point versus point & Point versus point & Curve versus curve & Curve versus curve\\
Unchanged & May change & May change & May change\\
 & Assumes a flat MRR zero curve & Based on MRR forward curve & Based on spot-rate curve\\
Does not capture changes in credit risk over time & Assumes flat MRR zero curve & More complex calculation; yield spread does not match FRN cash flows & Spot rates \(z_i\) derived from the yield curve\\\hline
\end{tabular}
\end{center}''')

replace_raw(121, 1, r'''\textbf{Corporate bond.} Per £100 face, initial price is 104.346 \((FV=100,I/Y=2.75\%/2=1.375\%,PMT=3.25/2=1.625,N=20)\); after six months the price is 104.155 \((N=19)\). Price depreciation is \((104.155-104.346)/104.346=-0.183\%\). Coupon income of 1.625 is 1.557\% of the initial price, producing a 1.374\% six-month return (2.75\% annualized).\par
\textbf{UK gilt.} Initial price is 99.565 \((FV=100,I/Y=1.8\%/2=0.9\%,PMT=1.75/2=0.875,N=19)\); after six months it is 99.586 \((N=18)\). Price appreciation is \((99.586-99.565)/99.565=0.021\%\). Coupon income of 0.875 is 0.879\% of initial price, producing a 0.9\% six-month return (1.80\% annualized). The annualized roll-down return difference is \(2.75\%-1.8\%=0.95\%\).''')

replace_raw(125, 1, r'''A manager considers two industrial bonds for one year:
\begin{center}\small
\begin{tabular}{lrrrr}
\hline
Issuer & Rating & Effective spread duration & YTM & Credit spread\\\hline
A-rated industrial & A2 & 5.0 & 4.0\% & 100 bps\\
B-rated industrial & B2 & 7.0 & 6.5\% & 350 bps\\\hline
\end{tabular}
\end{center}
Historical annual default probabilities are 0.27\% for A2 and 3.19\% for B2; both have assumed 40\% recovery. Compute excess returns with unchanged spreads and assess B's risk compensation; then choose the more attractive bond if spreads widen by 10\%.''')

replace_raw(133, 1, r'''A steeper credit curve means \(\operatorname{CDSspread}_{10y}-\operatorname{CDSspread}_{5y}\) increases. Buy protection on €10 million of ten-year CDS and sell protection on a duration-matched five-year CDS. The effective spread duration ratio is \(8.680/4.669=1.859\); hence the five-year notional is \(\text{€}10{,}000{,}000\times1.859=\text{€}18{,}590{,}000\). The annotation emphasizes matching notional by duration.''')

replace_raw(133, 2, r'''For a 10 bp increase in five-year CDS spreads and a 20 bp increase in ten-year spreads, the five-year long-risk leg loses \(\text{€}18{,}590{,}000\times(-0.1\%\times4.669)=-\text{€}86{,}800\). The ten-year short-risk leg gains \(-\text{€}10{,}000{,}000\times(-0.2\%\times8.68)=\text{€}173{,}600\). Net gain is \(\text{€}173{,}600-\text{€}86{,}800=\text{€}86{,}800\). The Chinese annotation asks for a qualitative explanation of the gain or loss from spread changes.''')

replace_raw(150, 0, r'''A bond position has \$75 million face value, modified duration 9.887, and price 104.0175 per 100 face. Estimate one-month 99\% VaR over 21 trading days, assuming normal returns. The source states daily yield volatility as 150 bps but subsequently uses 0.015\% in its calculation; this inconsistency is in the source. Using the source's calculation,
\[
2.33\times0.015\%\times\sqrt{21}=0.16\%,\qquad
\$75\text{ million}\times1.040175\times(-9.887\times0.16\%)=-\$1{,}234{,}105.
\]''')

replace_raw(167, 0, r'''A manager executes a buy order at \$30.50; the arrival price was \$30.00. The selected index stood at \$500 on order entry and had VWAP \$505 over the trade. With stock beta 1.25,
\[
\text{Total arrival cost}=\frac{\$30.50-\$30.00}{\$30.00}=166.7\text{ bps},\quad
\text{Index cost}=\frac{\$505-\$500}{\$500}=100\text{ bps},
\]
so market-adjusted cost is \(166.7-1.25(100)=41.7\) bps.''')

replace_on_page(102, '{\\small\\noindent Receive-floating', '{\\small\\noindent C. Receive-floating')
replace_on_page(121, '{\\small\\noindent Calculate the annualized', '{\\small\\noindent 1. Calculate the annualized')
replace_on_page(143, 'likelinood', 'likelihood')
replace_on_page(143, "borrower' liquidity", "borrower's liquidity")
replace_on_page(164, 'lmpulse Robotics', 'Impulse Robotics')
replace_on_page(164, 'Robotics Is made', 'Robotics is made')
replace_on_page(164, 'porttollo', 'portfolio')
replace_on_page(165, 'EXample', 'Example')

replace_on_page(29,
                'Forward-looking: price/projected earnings & 50\\% & Forward-looking: long-term projected earnings growth & 50\\%\\\\\nHistorical: price/book & 12.5\\% & Historical earnings growth & 12.5\\%\\\\',
                'Forward-looking measures & 50.0\\% & Forward-looking measures & 50.0\\%\\\\\nPrice to projected earnings & 50\\% & Long-term projected earnings growth & 50\\%\\\\\nHistorical measures & 50.0\\% & Historical measures & 50.0\\%\\\\\nPrice to book & 12.5\\% & Historical earnings growth & 12.5\\%\\\\')

insert_before_on_page(33,
    r'\noindent\hspace*{4.5mm}IC is expected information coefficient',
    'In each case, portfolio and benchmark weights total 1. The underweight and overweight totals are respectively 0 and 0 for active share 0; 1 and 1 for active share 1; 0.2 and 0.2 for active share 0.2; and 0.3 and 0.3 for active share 0.3.\\par\n')

replace_on_page(91,
    'BM expects the government yield curve to flatten over six months and chooses a duration-neutral flattener using zero-coupon bonds.',
    'BM expects the government yield curve to flatten over six months. Because she does not know whether this will accompany higher or lower rates, she chooses a duration-neutral flattener using zero-coupon bonds.')

insert_before_on_page(113,
    r'\noindent *Per 100 of par value.',
    r'''\[
MV_A=\text{€}100{,}000{,}000(0.95+0.015)=\text{€}96{,}500{,}000,\qquad
MV_B=\text{€}200{,}000{,}000(0.97+0.02)=\text{€}198{,}000{,}000.
\]
\(MV_{\rm total}=\text{€}294{,}500{,}000\), \(w_A=96.5/294.5=32.8\%\), and \(w_B=198/294.5=67.2\%\).\par
''')

insert_before_on_page(113,
    'Yield, G-, I-, ASW, Z-spread, and CDS-basis measures do not remove embedded-option risk.',
    r'''\begin{center}\scriptsize
\begin{tabular}{p{.17\linewidth}p{.23\linewidth}p{.19\linewidth}p{.17\linewidth}p{.16\linewidth}}
\hline
Measure & Comparison & Maturity & Type & Option risk\\\hline
Yield spread & Point versus point & Mismatch possible & Absolute & Not removed\\
G-spread & Point versus point & Matched & Absolute & Not removed\\
I-spread & Point versus point & Matched & Relative & Not removed\\
ASW & Point versus point & Matched & Relative & Not removed\\
Z-spread & Curve versus curve & -- & Absolute & Not removed\\
CDS basis & Z-spread versus CDS spread & Matched & Relative & Not removed\\
OAS & Tree versus tree & -- & Absolute & Removed\\\hline
\end{tabular}
\end{center}
''')

# Restore source wording and explanatory lines in previously structured blocks.
replace_on_page(86, 'Buy contract for future bond delivery', 'Purchase contract for future bond delivery')
replace_on_page(86, 'Swap carry; up-front and mark-to-market collateral', 'Swap carry; up-front/mark-to-market collateral (receive fixed, pay floating)')
replace_on_page(89, 'Cash bond purchase (bullet)', 'Cash bond purchase ("bullet")')
replace_on_page(89, 'Buy contract for forward bond delivery', 'Purchase contract for forward bond delivery')
replace_on_page(89, 'Swap mark-to-market gain; carry (fixed minus floating rate)', 'Swap MTM gain; "carry" (fixed minus floating rate)')
replace_on_page(91, 'Initial position & Yield & Price', 'Tenor & Yield & Price')
replace_on_page(91, 'Position & Yield & Price', 'Tenor & Yield & Price')
replace_on_page(91, 'After six months:', 'After six months, the portfolio looks as follows:')
replace_on_page(91,
    'BM expects the government yield curve to flatten over six months. Because she does not know whether this will accompany higher or lower rates, she chooses a duration-neutral flattener using zero-coupon bonds.',
    'BM expects the government yield curve to flatten over the next six months, and her lack of a view as to whether this will occur amid lower or higher rates causes her to choose a duration-neutral flattener strategy. She decides to enter the following trade (portfolio of zero-coupon bonds).')

insert_before_on_page(98,
    r'\textbf{Key-rate duration comparison.}',
    'A financial analyst at an in-house asset manager fund compares the active portfolio with a benchmark index by key-rate duration across maturities.\\par\n')

replace_on_page(101,
    'Carry (higher minus lower yield) if uncovered interest parity fails',
    'Carry (higher yield minus lower yield), assuming uncovered interest parity does not hold')
replace_on_page(101,
    'Short-term lower-yield floating-rate loan rolled over to maturity',
    'Short-term, lower-yield floating-rate loan rolled over until maturity')
replace_on_page(101,
    'Short-term lower-yield floating-rate loan rolled over to maturity',
    'Short-term, lower-yield floating-rate loan rolled over until maturity')
replace_on_page(101,
    'Carry plus long-versus-short rate differential for the lower-yield currency',
    'Carry (higher yield minus lower yield) plus long- versus short-term rate differential for lower-yielding currency')
replace_on_page(101,
    'Higher floating yield minus lower fixed yield',
    'Carry (higher floating yield minus lower fixed yield)')
replace_on_page(101,
    'Higher minus lower floating yield',
    'Carry (higher floating yield minus lower floating yield)')

replace_on_page(103,
    "The portfolios have similar duration and respond similarly to parallel yield-curve shifts, apart from convexity differences, but react quite differently to changes in the curve's slope.",
    "Although Portfolios A and B have similar duration and therefore perform similarly if the yield curve experiences a parallel shift (except for the convexity difference), they perform very differently under various yield-curve slope scenarios.")
replace_on_page(103,
    'A US-based manager plans to invest in Australian-dollar zero-coupon bonds. Over the next year the manager expects the Australian zero-coupon yield curve to shift down 60 bps in parallel and AUD to appreciate 0.25\\% against USD. The manager compares bullet and barbell portfolios:',
    'A US-based portfolio manager plans to invest in Australian zero-coupon bonds denominated in Australian dollars (AUD). He projects that over the next 12 months, the Australian zero-coupon yield curve will shift down 60 bps in parallel and AUD will appreciate 0.25\\% against USD. He weighs bullet and barbell strategies over a one-year investment horizon:')
replace_on_page(103,
    'Investment horizon (years) & 1.0 & 1.0',
    'Investment horizon (years) & 1.0 & 1.0')
replace_on_page(103,
    'Average portfolio bond price today',
    'Average bond price in portfolio (today)')
replace_on_page(103,
    'Average bond price in one year, stable curve',
    'Average portfolio bond price (in 1 year/stable yield curve)')
replace_on_page(103,
    'Expected effective duration in one year',
    'Expected portfolio effective duration (in 1 year)')
replace_on_page(103,
    'Expected convexity in one year',
    'Expected portfolio convexity (in 1 year)')
replace_on_page(103,
    'Expected AUD yield change',
    'Expected change in AUD zero-coupon yields')
replace_on_page(103,
    'Expected AUD appreciation against USD',
    'Expected change in AUD versus USD')
replace_on_page(107,
    'interpolated swap spread (I-spread)',
    'interpolated spread (I-spread)')

replace_on_page(109,
    'Then assume the 10-year government yield rises 15 bps while the 7-year yield does not change; calculate the bank bond\'s percentage price change if each spread stays constant.',
    'An increase in expected inflation causes the government yield curve to steepen, with a 15-point rise in the 10-year government bond YTM and no change in the 7-year government YTM. If the respective bank-bond spread measures remain unchanged, calculate the expected bank-bond percentage price change in each case and explain which measure better represents the market change.')
replace_on_page(109,
    'A portfolio manager compares these annual-coupon bonds:',
    'A portfolio manager considers the following annual coupon bonds:')
replace_on_page(111,
    'A portfolio manager compares these annual-coupon bonds:',
    'A portfolio manager considers the following annual coupon bonds:')
replace_on_page(113,
    'A European portfolio manager has the following two bonds and must calculate portfolio OAS:',
    'A European portfolio manager is presented with the following information on a portfolio of two bonds. Calculate the OAS of the portfolio:')

insert_before_on_page(103,
    r'Add the expected 0.25\% AUD appreciation to convert the foreign-currency returns to USD returns.',
    r'The foreign-currency return \(R_{FC}\) is the sum of roll-down return and the price change due to yield-to-maturity changes; the FX return \(R_{FX}\) is 0.25\%.\par' + '\n')

TEX.write_text(text, encoding='utf-8')
print('Applied visual line-proof corrections to Pathway PDF note')
