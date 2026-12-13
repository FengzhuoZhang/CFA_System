from pathlib import Path
import json
import re
import shutil
import subprocess
import unicodedata

ROOT = Path(__file__).resolve().parents[2]
ORIG = ROOT / 'original_files'
OUT = ROOT / 'extracted_files'
PICS = OUT / 'pictures'
POPPLER = Path('/Users/fengzz/.cache/codex-runtimes/codex-primary-runtime/dependencies/native/poppler/poppler/bin')

FILES = {
    1: ORIG / 'Core 1 Asset Allocation 笔记.pdf',
    2: ORIG / 'Core 2 Portfolio Construction 笔记.pdf',
    3: ORIG / 'Core 3 Performance Measurement 笔记.pdf',
}

# Figures with graphical information beyond the text itself.
VISUAL = {
    1: {3, 4, 5, 36, 44},
    2: {6, 16, 17, 18, 19, 20, 21, 22, 23, 28, 29, 30, 31, 32, 34, 41, 45, 50, 67, 69, 71, 117},
    3: {9, 22, 36},
}

CORE3_ATTR_TABLE = r'''\begin{center}\small
\begin{tabular}{lcccc}
Sector & Portfolio weight \(w_i\) & Benchmark weight \(W_i\) & Portfolio return \(R_i\) & Benchmark return \(B_i\)\\\hline
Energy & 20\% & 50\% & 6\% & 4\%\\
Technology & 80\% & 50\% & -10\% & 2\%\\
Total & 100\% & 100\% & -6.8\% & 3\%\\
\end{tabular}\end{center}'''

TEX = {
    1: {
        40: r'''\paragraph*{Strategic considerations}
\begin{center}\footnotesize
\begin{tabular}{p{0.43\linewidth}p{0.48\linewidth}}
\textbf{Factor} & \textbf{Impact on rebalancing ranges}\\\hline
Higher transaction costs & Wider\\
More risk-averse investors & Tighter\\
Less correlated with others & Tighter\\
Beliefs in momentum / mean-reversion & Wider / tighter\\
Taxes & Wider and asymmetric\\
Illiquid investments & Complicate rebalancing; commonly wider\\
Derivatives & Enabling synthetic rebalancing\\
\end{tabular}
\end{center}''',
        41: r'''\paragraph*{Case study: rebalancing ranges}
The table shows a simple four-asset strategic mix along with rebalancing ranges created under different approaches. The width of the rebalancing range under the proportional range approach is 0.20 of the strategic target.
\begin{center}\resizebox{\linewidth}{!}{\begin{tabular}{lcccc}
Asset class & Strategic target & Fixed width ranges & Proportional ranges (\(\pm1{,}000\) bps) & Cost-benefit ranges\\\hline
Domestic equity & 40\% & 35\%--45\% & 36\%--44\% & 35\%--45\%\\
International equity & 25\% & 20\%--30\% & 22.5\%--27.5\% & 19\%--31\%\\
Emerging markets & 15\% & 10\%--20\% & 13.5\%--16.5\% & 12\%--18\%\\
Fixed income & 20\% & 15\%--25\% & 18\%--22\% & 19\%--21\%\\
\end{tabular}}\end{center}
State a reason that could explain why the international equity range is wider than the domestic equity range using the cost-benefit approach.''',
        42: r'''\paragraph*{Case study solution}
\begin{enumerate}
\item Higher transaction costs for international equity compared with domestic equity could explain the wider range under the cost-benefit approach.
\item International equity has a higher correlation with the balance of the portfolio than does domestic equity. If that is the case then, all else being equal, a wider band would be justified for international equity.
\end{enumerate}''',
    },
    2: {
        13: r'''\paragraph*{Levered portfolio equity return}
\[
R_p=\frac{(V_E+V_B)R_I-V_BR_B}{V_E}
=R_I+\frac{V_B}{V_E}(R_I-R_B).
\]''',
        47: r'''\paragraph*{Human capital}
\[
HC_0=\sum_{t=1}^{N}\frac{p(s_t)w_{t-1}(1+g_t)}{(1+r_f+y)^t}.
\]
Here \(p(s_t)\) is the probability of surviving to year or age \(t\), \(w_{t-1}\) is employment income in period \(t-1\), \(g_t\) is the annual wage growth rate, \(r_f\) is the nominal risk-free rate, \(y\) is the risk premium associated with occupational income volatility, and \(N\) is the length of working life in years.''',
        108: r'''\paragraph*{Equity sensitivity to assets and liabilities}
\[
\%\Delta E=\%\Delta A\,M-\%\Delta L\,(M-1),\qquad M=\frac{A}{E}.
\]
\(\%\Delta E\), \(\%\Delta A\), and \(\%\Delta L\) are the percentage changes in equity, assets, and liabilities. \(M\) is the financial leverage multiplier. The identity follows from \(A=L+E\).''',
        110: r'''\paragraph*{Duration of an institution's equity}
\[
D_E=D_A M-D_L(M-1)\frac{\Delta i}{\Delta y}.
\]
\(D_E\), \(D_A\), and \(D_L\) are the modified durations of the institution's equity capital, assets, and liabilities. The ratio \(\Delta i/\Delta y\) represents the relative sensitivity of asset and liability yields.''',
        112: r'''\paragraph*{Volatility of equity percentage change}
\[
\sigma_{\Delta E/E}^{2}=M^2\sigma_{\Delta A/A}^{2}+(M-1)^2\sigma_{\Delta L/L}^{2}-2M(M-1)\rho\,\sigma_{\Delta A/A}\sigma_{\Delta L/L}.
\]
\(\rho\) is the correlation between percentage changes in asset and liability values.''',
        122: r'''\paragraph*{VWAP transaction cost estimate}
\[
\text{Cost}=\text{trade size}\times
\begin{cases}
\text{trade VWAP}-\text{benchmark VWAP},&\text{buy order},\\
\text{benchmark VWAP}-\text{trade VWAP},&\text{sell order}.
\end{cases}
\]''',
    },
    3: {
        1: r'\paragraph*{Attribution example}' + CORE3_ATTR_TABLE + r'''\[
\begin{aligned}R&=(20\%)(6\%)+(80\%)(-10\%)=-6.8\%\\
B&=(50\%)(4\%)+(50\%)(2\%)=3\%\\
\text{Excess return}&=-6.8\%-3\%=-9.8\%\end{aligned}\]''',
        2: r'\paragraph*{Allocation effect preview}' + CORE3_ATTR_TABLE + r'''Only the portfolio and benchmark weights and benchmark returns are used for this calculation.\[
R_{\mathrm{alloc}}=(20\%)(4\%)+(80\%)(2\%)=2.4\%,\qquad
R_{\mathrm{alloc}}-B=2.4\%-3\%=-0.6\%.\]''',
        3: r'\paragraph*{Security selection effect preview}' + CORE3_ATTR_TABLE + r'''Only the benchmark weights and portfolio and benchmark returns are used for this calculation.\[
R_{\mathrm{select}}=(50\%)(6\%)+(50\%)(-10\%)=-2\%,\qquad
R_{\mathrm{select}}-B=-2\%-3\%=-5\%.\]''',
        4: r'\paragraph*{Interaction effect preview}' + CORE3_ATTR_TABLE + r'''The three components sum to the excess return: \(-9.8\%\). Therefore\[
\text{interaction effect}=-9.8\%-(-0.6\%)-(-5\%)=-4.2\%.\]''',
        5: r'\paragraph*{Allocation effect (BHB model)}' + CORE3_ATTR_TABLE + r'''\[
\begin{aligned}A_i&=(w_i-W_i)B_i\\
A_{\mathrm{Energy}}&=(20\%-50\%)(4\%)=-1.2\%\\
A_{\mathrm{Technology}}&=(80\%-50\%)(2\%)=0.6\%\\
A&=-1.2\%+0.6\%=-0.6\%.\end{aligned}\]
The energy sector was underweighted relative to the benchmark; technology was overweighted.''',
        6: r'\paragraph*{Allocation effect (BF model)}' + CORE3_ATTR_TABLE + r'''\[
\begin{aligned}A_i&=(w_i-W_i)(B_i-B)\\
A_{\mathrm{Energy}}&=(20\%-50\%)(4\%-3\%)=-0.3\%\\
A_{\mathrm{Technology}}&=(80\%-50\%)(2\%-3\%)=-0.3\%\\
A&=-0.3\%-0.3\%=-0.6\%.\end{aligned}\]''',
        7: r'\paragraph*{Security selection effect}' + CORE3_ATTR_TABLE + r'''\[
\begin{aligned}S_i&=(R_i-B_i)W_i\\
S_{\mathrm{Energy}}&=(6\%-4\%)(50\%)=1\%\\
S_{\mathrm{Technology}}&=(-10\%-2\%)(50\%)=-6\%\\
S&=1\%-6\%=-5\%.\end{aligned}\]''',
        8: r'\paragraph*{Interaction effect}' + CORE3_ATTR_TABLE + r'''\[
\begin{aligned}I_i&=(w_i-W_i)(R_i-B_i)\\
I_{\mathrm{Energy}}&=(20\%-50\%)(6\%-4\%)=-0.6\%\\
I_{\mathrm{Technology}}&=(80\%-50\%)(-10\%-2\%)=-3.6\%\\
I&=-0.6\%-3.6\%=-4.2\%.\end{aligned}\]''',
        12: r'''\paragraph*{Bond attribution example}
The portfolio overweighted long maturity bonds and underweighted short and intermediate maturities, expecting interest rates to fall. It also overweighted corporate bonds and underweighted government bonds, expecting credit spreads to narrow. Bond prices fell as market interest rates rose; corporate bonds lost more than government bonds as credit spreads widened. Both expectations were wrong.
\begin{center}\footnotesize
\begin{tabular}{llrrrr}
\multicolumn{6}{c}{Portfolio weights (\%)}\\
& & Short & Mid & Long & Total\\\hline
& Government & 10 & 10 & 20 & 40\\
& Corporate & 10 & 20 & 30 & 60\\
& Total & 20 & 30 & 50 & 100\\\hline
\multicolumn{6}{c}{Benchmark weights (\%)}\\
& Government & 20 & 20 & 15 & 55\\
& Corporate & 15 & 15 & 15 & 45\\
& Total & 35 & 35 & 30 & 100
\end{tabular}\end{center}
\begin{center}\footnotesize
\begin{tabular}{llrrrr}
\multicolumn{6}{c}{Duration: portfolio / benchmark}\\
& & Short & Mid & Long & Total\\\hline
Portfolio & Government & 4.42 & 7.47 & 10.21 & 8.08\\
Portfolio & Corporate & 4.40 & 7.40 & 10.06 & 8.23\\
Portfolio & Total & 4.41 & 7.43 & 10.12 & 8.17\\
Benchmark & Government & 4.42 & 7.47 & 10.21 & 7.11\\
Benchmark & Corporate & 4.40 & 7.40 & 10.06 & 7.29\\
Benchmark & Total & 4.41 & 7.43 & 10.12 & 7.22
\end{tabular}\end{center}
\begin{center}\footnotesize
\begin{tabular}{llrrrr}
\multicolumn{6}{c}{Contribution to duration: portfolio / benchmark}\\
& & Short & Mid & Long & Total\\\hline
Portfolio & Government & 0.44 & 0.75 & 2.04 & 3.23\\
Portfolio & Corporate & 0.44 & 1.48 & 3.02 & 4.94\\
Portfolio & Total & 0.88 & 2.23 & 5.06 & 8.17\\
Benchmark & Government & 0.88 & 1.49 & 1.53 & 3.91\\
Benchmark & Corporate & 0.66 & 1.11 & 1.51 & 3.28\\
Benchmark & Total & 1.54 & 2.60 & 3.04 & 7.19
\end{tabular}\end{center}
\begin{center}\footnotesize
\begin{tabular}{llrrrr}
\multicolumn{6}{c}{Return: portfolio / benchmark (\%)}\\
& & Short & Mid & Long & Total\\\hline
Portfolio & Government & -3.48 & -5.16 & -4.38 & -4.35\\
Portfolio & Corporate & -4.33 & -6.14 & -5.42 & -5.48\\
Portfolio & Total & -3.91 & -5.81 & -5.00 & -5.03\\
Benchmark & Government & -3.48 & -5.16 & -4.38 & -4.34\\
Benchmark & Corporate & -4.33 & -6.14 & -5.86 & -5.44\\
Benchmark & Total & -3.84 & -5.58 & -5.12 & -4.83
\end{tabular}\end{center}
\begin{center}\footnotesize
\begin{tabular}{llrrrr}
\multicolumn{6}{c}{Contribution to return: portfolio / benchmark (\%)}\\
& & Short & Mid & Long & Total\\\hline
Portfolio & Government & -0.35 & -0.52 & -0.88 & -1.74\\
Portfolio & Corporate & -0.43 & -1.23 & -1.63 & -3.29\\
Portfolio & Total & -0.78 & -1.74 & -2.50 & -5.03\\
Benchmark & Government & -0.70 & -1.03 & -0.66 & -2.39\\
Benchmark & Corporate & -0.65 & -0.92 & -0.88 & -2.45\\
Benchmark & Total & -1.35 & -1.95 & -1.54 & -4.83
\end{tabular}\end{center}
The active return was \(-5.03\%-(-4.83\%)=-0.20\%\).''',
        30: r'''\paragraph*{Upside and downside capture example}
Classify each month by the sign of benchmark return \(R(B)\); then compute geometric averages for upside and downside separately.
\begin{center}\small
\begin{tabular}{r r r l}
Month & Manager return \(R(m)\) & Benchmark return \(R(B)\) & Classification\\\hline
1 & 0.6\% & 1.0\% & Upside\\
2 & -0.3\% & -0.5\% & Downside\\
3 & 1.0\% & 1.5\% & Upside\\
4 & 0.1\% & 0.2\% & Upside\\
5 & -1.0\% & -2.0\% & Downside\\
6 & 0.5\% & 0.6\% & Upside\\
7 & 0.2\% & 0.1\% & Upside\\
8 & -0.8\% & -1.0\% & Downside\\
9 & 0.8\% & 1.0\% & Upside\\
10 & 0.4\% & 0.5\% & Upside
\end{tabular}\end{center}
Geometric averages: upside manager 0.51\%, upside benchmark 0.70\%; downside manager -0.70\%, downside benchmark -1.17\%. Thus \(UC=72.8\%\) and \(DC=59.8\%\).''',
        28: r'''\paragraph*{Target semideviation and Sortino ratio}
\[
SR_D=\frac{E(r_p)-r_T}{\sigma_D}
=\frac{\text{average portfolio return}-\mathrm{MAR}}{\text{target semideviation}}.
\]
Target semideviation is \(\sqrt{\sum(r_p-r_T)^2/N}\), using only observations where \(r_p\leq r_T\).''',
        34: r'''\paragraph*{Time-weighted return}
\[
r_{TWR}=\prod_{i=1}^{n}(1+r_{t,i})-1.
\]
Here \(r_{t,1}\) through \(r_{t,n}\) are the subperiod returns.''',
        35: r'''\paragraph*{Simple portfolio return}
\[
r_t=\frac{V_1-V_0}{V_0}.
\]
\(V_1\) is the ending portfolio value and \(V_0\) is the beginning value.''',
        37: r'''\paragraph*{True time-weighted rate of return: example answer}
\[
\begin{aligned}
r_{t,1}&=\frac{(109{,}000-10{,}000)-100{,}000}{100{,}000}=-1\%,\\
r_{t,2}&=\frac{110{,}550-109{,}000}{109{,}000}=1.42\%,\\
r_{TWR}&=(1+r_{t,1})(1+r_{t,2})-1\\
&=(1-0.01)(1+0.0142)-1=0.41\%.
\end{aligned}
\]''',
        38: r'''\paragraph*{Modified Dietz return}
\[
r_{\mathrm{ModDietz}}=\frac{V_1-V_0-CF}{V_0+\sum_{i=1}^{n}CF_iw_i},
\qquad w_i=\frac{CD-D_i}{CD}.
\]
Cash inflows have a positive sign and cash outflows a negative sign. \(CD\) is the number of calendar days in the period; \(D_i\) is the number of days from the period's beginning to the cash flow \(CF_i\).''',
        39: r'''\paragraph*{Modified Dietz and modified IRR: example answer}
\[
\begin{aligned}
r_{\mathrm{ModDietz}}&=\frac{110{,}550-100{,}000-10{,}000}{100{,}000+10{,}000(25/30)}=0.51\%,\\
110{,}550&=10{,}000(1+r)^{25/30}+100{,}000(1+r),\\
r&=0.51\%.
\end{aligned}
\]''',
        46: r'''\paragraph*{Modified Dietz composite return example}
\[
\begin{aligned}
r_{\mathrm{ModDietz}}&=\frac{V_1-V_0-CF}{V_0+\sum_{i=1}^{n}CF_iw_i}\\
&=\frac{456.26-452.82-10.5-12-(-18)-(-10.5)-(-2.5)}{460.54}\\
&=2.59\%.
\end{aligned}
\]''',
        47: r'''\paragraph*{Dispersion measures: Golden equity composites, full year 20XX}
\begin{center}\small
\begin{tabular}{lrr}
Portfolio & Beginning value (\$) & 20XX return\\\hline
A & 116,358 & 2.95\%\\
B & 80,836 & 2.81\%\\
C & 120,179 & 2.76\%\\
D & 87,250 & 2.70\%\\
E & 103,281 & 2.62\%\\
F & 113,071 & 2.58\%\\
G & 99,963 & 2.52\%\\
H & 106,870 & 2.39\%\\
I & 78,725 & 2.33\%\\
J & 61,869 & 2.16\%
\end{tabular}\end{center}''',
    },
}

# A selection of formula screenshots is transcribed directly in math mode rather
# than relying on character recognition of subscripts and Greek characters.
MATH = {
  1: {
    18: r'\begin{array}{ll}\text{Economic risk}&\text{Warning signs}\\\text{Fiscal deficit / GDP}&>4\%\\\text{Debt / GDP}&>70\%-80\%\\\text{Foreign debt / GDP}&>50\%\\\text{Current account deficit / GDP}&>4\%\\\text{Foreign exchange reserves}&<100\%\text{ of short-term debt}\end{array}',
    19: r'E(R_e) \approx \frac{D_1}{P}+g',
    20: r'E(R_e) \approx \frac{D}{P}+(\%\Delta E-\%\Delta S)+\%\Delta P/E',
    21: r'RP_i^G=\beta_{i,GM}RP_{GM}=\rho_{i,GM}\sigma_i\left(\frac{RP_{GM}}{\sigma_{GM}}\right)',
    22: r'RP_i^S=1\times RP_i^S=1\times\sigma_i\left(\frac{RP_i^S}{\sigma_i}\right)',
    23: r'RP_i=\varphi RP_i^G+(1-\varphi)RP_i^S',
    24: r'E(R_{re})=\text{Cap rate}+\text{NOI growth rate}',
    25: r'E(R_{re})=\text{Cap rate}+\text{NOI growth rate}-\%\Delta\text{Cap rate}',
    26: r'\begin{aligned}E(\%\Delta S_{d/f})={}&(r^d-r^f)+(\mathrm{Term}^d-\mathrm{Term}^f)\\&+(\mathrm{Credit}^d-\mathrm{Credit}^f)+(\mathrm{Equity}^d-\mathrm{Equity}^f)\\&+(\mathrm{Liquid}^d-\mathrm{Liquid}^f)\end{aligned}',
    27: r'\begin{array}{lccccc}\text{Asset}&r^d-r^f&\Delta\mathrm{Term}&\Delta\mathrm{Credit}&\Delta\mathrm{Equity}&\Delta\mathrm{Liquid}\\\text{Money market}&\checkmark&&&&\\\text{Government bonds}&\checkmark&\checkmark&&&\\\text{Corporate bonds}&\checkmark&\checkmark&\checkmark&&\\\text{Publicly traded equities}&\checkmark&\checkmark&\checkmark&\checkmark&\\\text{Private assets}&\checkmark&\checkmark&\checkmark&\checkmark&\checkmark\end{array}',
    28: r'\begin{gathered}\begin{aligned}\sigma_p^2={}&W_A^2\sigma_A^2+W_B^2\sigma_B^2+W_C^2\sigma_C^2\\&+2W_AW_B\operatorname{Cov}(A,B)+2W_AW_C\operatorname{Cov}(A,C)+2W_BW_C\operatorname{Cov}(B,C)\end{aligned}\\[1em]\begin{array}{c|ccc}\text{VCV matrix}&A&B&C\\\hline A&\sigma_A^2&\operatorname{Cov}(A,B)&\operatorname{Cov}(A,C)\\B&\operatorname{Cov}(A,B)&\sigma_B^2&\operatorname{Cov}(B,C)\\C&\operatorname{Cov}(A,C)&\operatorname{Cov}(B,C)&\sigma_C^2\end{array}\end{gathered}',
    29: r'r_i=\alpha_i+\sum_{k=1}^{K}\beta_{ik}F_k+\epsilon_i',
    30: r'\begin{aligned}E(R_A)&=\alpha_A+\beta_{1,A}F_1+\beta_{2,A}F_2+\beta_{3,A}F_3+\epsilon_A\\E(R_B)&=\alpha_B+\beta_{1,B}F_1+\beta_{2,B}F_2+\beta_{3,B}F_3+\epsilon_B\\\sigma_A^2&=\beta_{1,A}^2\sigma_{F1}^2+\beta_{2,A}^2\sigma_{F2}^2+\beta_{3,A}^2\sigma_{F3}^2\\&\quad+2\beta_{1,A}\beta_{2,A}\operatorname{Cov}(F_1,F_2)+2\beta_{1,A}\beta_{3,A}\operatorname{Cov}(F_1,F_3)\\&\quad+2\beta_{2,A}\beta_{3,A}\operatorname{Cov}(F_2,F_3)\end{aligned}',
    31: r'\begin{aligned}E(R_A)&=\alpha_A+\beta_{1,A}F_1+\beta_{2,A}F_2+\beta_{3,A}F_3+\epsilon_A\\E(R_B)&=\alpha_B+\beta_{1,B}F_1+\beta_{2,B}F_2+\beta_{3,B}F_3+\epsilon_B\\\sigma_B^2&=\beta_{1,B}^2\sigma_{F1}^2+\beta_{2,B}^2\sigma_{F2}^2+\beta_{3,B}^2\sigma_{F3}^2\\&\quad+2\beta_{1,B}\beta_{2,B}\operatorname{Cov}(F_1,F_2)+2\beta_{1,B}\beta_{3,B}\operatorname{Cov}(F_1,F_3)\\&\quad+2\beta_{2,B}\beta_{3,B}\operatorname{Cov}(F_2,F_3)\end{aligned}',
    32: r'\begin{aligned}\operatorname{Cov}(A,B)&=\beta_{1,A}\beta_{1,B}\sigma_{F1}^2+\beta_{2,A}\beta_{2,B}\sigma_{F2}^2+\beta_{3,A}\beta_{3,B}\sigma_{F3}^2\\&\quad+(\beta_{1,A}\beta_{2,B}+\beta_{2,A}\beta_{1,B})\operatorname{Cov}(F_1,F_2)\\&\quad+(\beta_{1,A}\beta_{3,B}+\beta_{3,A}\beta_{1,B})\operatorname{Cov}(F_1,F_3)\\&\quad+(\beta_{2,A}\beta_{3,B}+\beta_{3,A}\beta_{2,B})\operatorname{Cov}(F_2,F_3)\end{aligned}',
    33: r'\begin{array}{c|ccc}\text{Factor VCV}&F_1&F_2&F_3\\\hline F_1&\sigma_{F1}^2&\operatorname{Cov}(F_1,F_2)&\operatorname{Cov}(F_1,F_3)\\F_2&\operatorname{Cov}(F_1,F_2)&\sigma_{F2}^2&\operatorname{Cov}(F_2,F_3)\\F_3&\operatorname{Cov}(F_1,F_3)&\operatorname{Cov}(F_2,F_3)&\sigma_{F3}^2\end{array}',
    34: r'\begin{aligned}R_t&=(1-\lambda)r_t+\lambda R_{t-1},\quad 0<\lambda<1\\\operatorname{var}(r)&=\frac{1+\lambda}{1-\lambda}\operatorname{var}(R)>\operatorname{var}(R)\end{aligned}',
    35: r'\begin{aligned}\sigma_t^2&=\gamma+\alpha\sigma_{t-1}^2+\beta\eta_t^2\\&=\gamma+(\alpha+\beta)\sigma_{t-1}^2+\beta(\eta_t^2-\sigma_{t-1}^2)\end{aligned}',
    37: r'\mathrm{MCTR}_i=\beta_i\sigma_p',
    38: r'\mathrm{ACTR}_i=\mathrm{Weight}_i\times\mathrm{MCTR}_i',
    39: r'\text{Ratio of excess return to MCTR}=\frac{E(r_i)-r_f}{\mathrm{MCTR}_i}',
    43: r'\begin{aligned}U_m&=E(R_m)-0.005\lambda\sigma_m^2\\U_m&=E(R_m)-0.5\lambda\sigma_m^2\end{aligned}',
    46: r'w_i\operatorname{Cov}(r_i,r_p)=\frac{1}{n}\sigma_p^2',
    47: r'\begin{aligned}U&=E(R)-\tfrac{1}{2}\lambda\sigma^2\\w^*&=\frac{1}{\lambda}\frac{\mu-r}{\sigma^2}\end{aligned}',
    48: r'r_{at}=r_{pt}(1-t)',
    49: r'\sigma_{at}=\sigma_{pt}(1-t)',
    50: r'R_{at}=\frac{R_{pt}}{1-t}',
  },
  2: {
    0: r'\text{Effective number of stocks}=\frac{1}{\sum_i w_i^2}=\frac{1}{\mathrm{HHI}}',
    2: r'\mathrm{AveModDur}=\sum_i\mathrm{ModDur}_i\left(\frac{MV_i}{MV}\right)',
    3: r'\mathrm{AveConvexity}=\sum_i\mathrm{Convexity}_i\left(\frac{MV_i}{MV}\right)',
    4: r'\mathrm{Effective\ Convexity}=\frac{PV_-+PV_+-2PV_0}{(\Delta\mathrm{Curve})^2PV_0}',
    7: r'\text{Rolldown return}=\frac{\text{bond price}_{\text{end of horizon}}-\text{bond price}_{\text{beginning of horizon}}}{\text{bond price}_{\text{beginning of horizon}}}',
    8: r'E(\Delta\text{price from yield views})=-\mathrm{ModDur}\,\Delta\mathrm{Yield}+\tfrac12\mathrm{Convexity}(\Delta\mathrm{Yield})^2',
    9: r'E(\Delta\text{price from spread views})=-\mathrm{ModSpreadDur}\,\Delta\mathrm{Spread}+\tfrac12\mathrm{Convexity}(\Delta\mathrm{Spread})^2',
    10: r'R_{DC}=\sum_i w_i(1+R_{FC,i})(1+R_{FX,i})-1',
    14: r'\mathrm{Leverage}_{\text{futures}}=\frac{\text{notional value}-\text{margin}}{\text{margin}}',
    35: r'C_t=RC_t\times(CC-PIC_t)',
    36: r'\begin{aligned}D_t&=R D_{t-1}(1+G)\\NAV_t&=NAV_{t-1}(1+G)+C_t-D_t\end{aligned}',
    76: r'FV_{t,\mathrm{infl}}=PV\left(\frac{1+R(1-t_x)}{1+\mathrm{infl}}\right)^N',
    77: r'FV_{CG,B,\mathrm{infl}}=PV\left(\frac{(1+R)^N(1-t_{CG})+t_{CG}B}{(1+\mathrm{infl})^N}\right)',
    108: r'\%\Delta E=\%\Delta A(M)-\%\Delta L(M-1)',
  },
  3: {
    0: r'\begin{aligned}R&=\sum_{i=1}^{n}w_iR_i\\B&=\sum_{i=1}^{n}W_iB_i\end{aligned}',
    10: r'R_p-R_f=\alpha_p+\beta_{p1}\mathrm{RMRF}+\beta_{p2}\mathrm{SMB}+\beta_{p3}\mathrm{HML}+\beta_{p4}\mathrm{WML}+\epsilon_p',
    24: r'S_A=\frac{\overline{R_A}-\overline{R_f}}{\widehat\sigma_A}',
    25: r'T_A=\frac{\overline{R_A}-\overline{R_f}}{\widehat\beta_A}',
    26: r'IR=\frac{E(r_P)-E(r_B)}{\sigma(r_P-r_B)}',
    27: r'\text{Appraisal ratio}=\frac{\alpha}{\sigma_\epsilon}',
    29: r'\begin{aligned}UC(p,B,t)&=\frac{R(p,t)}{R(B,t)},\quad R(B,t)\geq0\\DC(p,B,t)&=\frac{R(p,t)}{R(B,t)},\quad R(B,t)<0\end{aligned}',
    31: r'\text{Capture ratio}=\frac{UC(m,B,t)}{DC(m,B,t)}',
    34: r'r_{TWR}=\prod_{i=1}^{n}(1+r_{t,i})-1',
    35: r'r_t=\frac{V_1-V_0}{V_0}',
    40: r'V_1=\sum_{i=1}^{n}\left[CF_i(1+r)^{w_i}\right]+V_0(1+r)',
    48: r'S_c=\sqrt{\frac{1}{n}\sum_{i=1}^{n}(r_i-\overline r_c)^2}',
    49: r'S_{caw}=\sqrt{\sum_{i=1}^{n}(r_i-\overline r_{proxy})^2w_i}',
  },
}

def escape(s: str) -> str:
    s = ''.join(ch for ch in s if ch == '\t' or (ord(ch) >= 32 and unicodedata.category(ch) not in ('Cf', 'Cs') and ch not in ('\ufe0f', '\u20e3')))
    s = s.replace('\t', '    ')
    replacements = {
        '\\': r'\textbackslash{}', '{': r'\{', '}': r'\}', '$': r'\$', '&': r'\&',
        '#': r'\#', '%': r'\%', '_': r'\_', '^': r'\textasciicircum{}',
        '~': r'\textasciitilde{}',
        '∆': r'$\Delta$', '△': r'$\Delta$', 'π': r'$\pi$',
        'λ': r'$\lambda$', 'σ': r'$\sigma$', 'φ': r'$\varphi$',
        'γ': r'$\gamma$', 'α': r'$\alpha$', '⍺': r'$\alpha$',
        'β': r'$\beta$', 'ε': r'$\epsilon$', '≈': r'$\approx$',
        '≠': r'$\ne$', '⬆': r'$\uparrow$', '⬇': r'$\downarrow$',
        '⬅': r'$\leftarrow$', '➡': r'$\rightarrow$',
        '❌': r'$\times$', '✔': r'$\checkmark$',
    }
    return ''.join(replacements.get(ch, ch) for ch in s)

def text_lines(s: str, indent: bool = False) -> list[str]:
    result = []
    for raw in s.splitlines():
        if not raw.strip():
            if result and result[-1] != r'\medskip': result.append(r'\medskip')
            continue
        lead = len(raw)-len(raw.lstrip())
        content = escape(re.sub(r' {3,}', '  ', raw.strip()))
        prefix = rf'\hspace*{{{min(lead,24)*0.13:.2f}em}}' if indent and lead else ''
        result.append(r'\noindent ' + prefix + content + r'\par')
    while result and result[-1] == r'\medskip': result.pop()
    return result

def get_pages(pdf: Path) -> list[str]:
    p = subprocess.run([str(POPPLER/'pdftotext'), '-layout', str(pdf), '-'], capture_output=True, check=True)
    return p.stdout.decode('utf-8','replace').split('\f')[:-1]

def get_image_pages(pdf: Path) -> list[int]:
    p = subprocess.run([str(POPPLER/'pdfimages'), '-list', str(pdf)], capture_output=True, text=True, check=True)
    return [int(line.split()[0]) for line in p.stdout.splitlines()[2:] if line.strip()]

def emit():
    OUT.mkdir(exist_ok=True)
    PICS.mkdir(exist_ok=True)
    for core, pdf in FILES.items():
        for stale in PICS.glob(f'core{core}-page*-image*.png'):
            stale.unlink()
        pages = get_pages(pdf)
        image_pages = get_image_pages(pdf)
        images = sorted(Path(f'/private/tmp/cfa_core{core}_imgs').glob('*.png'))
        assert len(images) == len(image_pages), (core, len(images), len(image_pages))
        ocr6 = json.loads((Path(__file__).resolve().parent / 'ocr_data' / f'cfa_core{core}_ocr.json').read_text())
        ocr11 = json.loads((Path(__file__).resolve().parent / 'ocr_data' / f'cfa_core{core}_ocr11.json').read_text())
        per_page = {n: [] for n in range(1,len(pages)+1)}
        for i,p in enumerate(image_pages): per_page[p].append(i)
        tex = [
            r'\documentclass[UTF8,a4paper,11pt]{ctexart}',
            r'\usepackage{amsmath,amssymb,graphicx,geometry,longtable,array}',
            r'\graphicspath{{./}{extracted_files/}}',
            r'\geometry{margin=22mm}',
            r'\setlength{\parindent}{0pt}',
            r'\setlength{\parskip}{2pt}',
            r'\emergencystretch=3em',
            r'\begin{document}',
            rf'\section*{{{escape(pdf.stem)}}}',
            rf'\noindent Transcribed from the source PDF ({len(pages)} pages).\par',
        ]
        for pno, page in enumerate(pages, 1):
            if pno > 1: tex.append(r'\clearpage')
            tex.append(rf'\subsection*{{Source page {pno}}}')
            tex.append(r'\begingroup\small')
            tex.extend(text_lines(page, indent=True))
            tex.append(r'\endgroup')
            if per_page[pno]:
                tex.append(r'\medskip')
            for i in per_page[pno]:
                if i in TEX[core]:
                    tex.append(TEX[core][i])
                elif i in VISUAL[core]:
                    outname = f'core{core}-page{pno:03d}-image{i:03d}.png'
                    shutil.copy2(images[i], PICS/outname)
                    tex.extend([
                        rf'\paragraph*{{Visual from source page {pno}}}',
                        r'\begin{center}',
                        rf'\includegraphics[width=\linewidth,height=0.68\textheight,keepaspectratio]{{pictures/{outname}}}',
                        r'\end{center}',
                    ])
                elif i in MATH[core]:
                    tex.extend([
                        rf'\paragraph*{{Equation from source page {pno}}}',
                        r'\[', MATH[core][i], r'\]',
                    ])
                else:
                    key = images[i].name
                    six = ocr6[key]['text'].strip()
                    eleven = ocr11[key]['text'].strip()
                    # Sparse-page recognition is most useful when the default
                    # recognition misses a table or yields materially less text.
                    val = eleven if len(eleven) > len(six)*1.2 else six
                    if val:
                        tex.extend([
                            rf'\paragraph*{{Text from source image {i+1} (page {pno})}}',
                            r'\begingroup\footnotesize\raggedright',
                            *text_lines(val),
                            r'\endgroup',
                        ])
        tex.append(r'\end{document}')
        target = OUT / (pdf.stem + '.tex')
        target.write_text('\n'.join(tex)+'\n', encoding='utf-8')
        print(target, 'pages',len(pages),'images',len(images),'visuals',len(VISUAL[core]),'math',len(MATH[core]))

if __name__ == '__main__': emit()
