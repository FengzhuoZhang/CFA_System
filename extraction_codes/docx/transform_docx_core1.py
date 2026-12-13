from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
import re

src = Path('/tmp/cfa_docx_conversion/core1qa/out.tex')
chunks = src.read_text().split('\n\n')

R = [
    (53, 53, r'''\textbf{Cambo's forecasting approach — strengths}
\begin{itemize}
\item The leading indicator--based approach is simple since it requires following a limited number of economic/financial variables.
\item Can focus on individual or composite variables that are readily available and easy to track.
\item Focuses on identifying/forecasting turning points in the business cycle.
\end{itemize}

\textbf{Chief economist's forecasting approach — strengths}
\begin{itemize}
\item Econometric models can be quite robust and can examine impact of many potential variables.
\item New data may be collected and consistently used within models to quickly generate output.
\item Models are useful for simulating effects of changes in exogenous variables.
\item Imposes discipline and consistency on the forecaster and challenges modeler to reassess prior view based on model results.
\end{itemize}

\textbf{Cambo's forecasting approach — weaknesses}
\begin{itemize}
\item Data subject to frequent revisions resulting in ``look-ahead'' bias.
\item ``Current'' data not reliable as input for historical analysis.
\item Overfitted in sample. Likely overstates forecast accuracy.
\item Can provide false signals on the economic outlook.
\item May provide little more than binary directional guidance (no/yes).
\end{itemize}

\textbf{Chief economist's forecasting approach — weaknesses}
\begin{itemize}
\item Models are complex and time consuming to formulate.
\item Requires future forecasts for the exogenous variables, which increases the estimation error for the model.
\item Model may be mis-specified, and relationships among variables may change over time.
\item Models may give false sense of precision.
\item Models perform badly at forecasting turning points.
\end{itemize}'''),
    (278, 280, r'''15. Using
\[
\mathrm{RP}_i^G=\rho_{i,\mathrm{GM}}\sigma_i
\left(\frac{\mathrm{RP}_{\mathrm{GM}}}{\sigma_{\mathrm{GM}}}\right),
\]
we can solve for each expected industry risk premium. The term in brackets is the Sharpe ratio for the GIM, computed as 3.5/8.5 = 0.412.'''),
    (469, 470, r'''\[
U_m^{\mathrm{LR}}=E(R_{s,m})-0.005\lambda\sigma^2(R_{s,m}).
\]'''),
    (510, 512, r'''The objective function is
\[
U_m^{\mathrm{LR}}=E(R_{s,m})-0.005\lambda\sigma^2(R_{s,m}),
\]
where \(\lambda=1.5\). The values for each portfolio are shown below.'''),
    (513, 515, r'''\begin{longtable}[]{@{}llll@{}}
\toprule
\endhead
\textbf{Portfolio} & \textbf{Expected surplus return} & \textbf{Surplus variance} & \textbf{Utility}\tabularnewline
1 & 13.00 & 576 & 8.68\tabularnewline
2 & 12.00 & 324 & 9.57\tabularnewline
3 & 11.00 & 361 & 8.29\tabularnewline
\bottomrule
\end{longtable}'''),
    (539, 540, r'''\[
w_i\operatorname{Cov}(r_i,r_p)=\frac{1}{n}\sigma_p^2.
\]'''),
    (545, 546, r'''\(\sigma_p^2\) = variance of the portfolio.'''),
    (560, 561, r'''\[
U_m=E(R_m)-0.005\lambda\sigma_m^2.
\]'''),
    (620, 621, r'''\[
U_m=E(R_m)-0.005\lambda\sigma_m^2.
\]'''),
    (633, 634, r'''\[
U_m=E(R_m)-0.005\lambda\sigma_m^2.
\]'''),
    (714, 715, r'''\[
\mathrm{PV}=\frac{\$100{,}000}{(1.022)^1}
+\frac{\$100{,}000(1.03)^1}{(1.022)^2}
+\frac{\$100{,}000(1.03)^2}{(1.022)^3}
+\cdots+\frac{\$100{,}000(1.03)^9}{(1.022)^{10}}.
\]'''),
    (840, 842, r'''\textbf{Identify the behavioral biases Young is most likely exhibiting.} (Circle the correct answers.) \textbf{Justify each response.}'''),
    (856, 858, r'''\textbf{Answer: Portfolio 3.} Portfolio 3 comes closest to meeting Young's desire to earn at least 6\% after tax per year without taking on additional incremental risk. Portfolio 3 offers a lower standard deviation than Portfolio 2, as summarized in Exhibit 3, while producing approximately the same return. Portfolio 1 achieves the highest returns but at a much greater level of volatility than Portfolio 3, not satisfying Young's risk criterion.

Given the \$500,000 minimum investment requirement for alternative assets, at Young's total portfolio size of \$5.5 million, the suggested 5\% allocation to private equity in Portfolio 2 results in only a \$275,000 exposure, insufficient to invest in private equity. Thus, Portfolio 2, as presented, is not viable, whereas Portfolio 1, with a private equity investment of \$550,000, meets the minimum requirement for alternative investments. This minimum investment requirement is not an issue for Portfolio 3 because it has no private equity component.'''),
    (868, 870, r'''\textbf{\$5.5 million account: Alternative 2.} The \$5.5 million account is after tax. Because after-tax volatility is lower than pre-tax volatility, the rebalancing range for an after-tax account is wider. The range reflected for Alternative 2 is 10.7\%, whereas the range for Alternative 1 is 8.0\% (to achieve the same risk constraint), reflecting the impact of taxes on the \$5.5 million account.

In addition, asset sales in the after-tax account result in taxes due. A wider target range allows more price movement before the rebalancing range is exceeded (and a decision must be made to initiate an asset sale, incur associated tax payments, and rebalance back to the target equity allocation). The after-tax account range is calculated by adjusting the pre-tax range for taxes. After-tax rebalancing range = Pre-tax rebalancing range / (1 -- Tax rate). \(8.0\%/(1-0.25)=10.67\%\).

\textbf{\$3.0 million account: Alternative 1.} The \$3.0 million is a tax-deferred retirement account. Because pre-tax volatility is higher than after-tax volatility, the rebalancing range for a pre-tax account is narrower. The range reflected for Alternative 1 is 8.0\%, whereas the range for Alternative 2 is 10.7\% (to achieve the same risk constraint), reflecting the impact of tax deferral on the \$3.0 million account versus the effect of taxes on the \$5.5 million account.'''),
    (877, 878, r'''\textbf{Answer: Change in constraints.}'''),
    (879, 881, r'''A change in constraints relates to material changes in constraints, such as time horizon, liquidity needs, asset size, and regulatory or other external constraints. In this case, Young's circumstances have changed; she is considering accepting the offer and retiring five years sooner than she originally anticipated.

A change in an investor's personal circumstances that may alter her risk appetite or risk capacity is considered to be a change in \emph{goals}. In this circumstance, Young's risk appetite or risk capacity have not changed, whereas the time horizon associated with her goals has.

A change in the investment beliefs or principles guiding an investor's investment activities is considered to be a change in \emph{beliefs}. In this circumstance, Young's guiding principles have not changed.'''),
    (889, 891, r'''\textbf{Answer: Reallocated Money Market.} As a general rule, the portion of a taxable asset owner's assets that is eligible for lower tax rates and deferred capital gains tax treatment should first be allocated to the investor's taxable accounts. Equities should generally be held in taxable accounts, whereas taxable bonds and high turnover trading strategies should generally be located in tax-exempt and tax-deferred accounts.

The reallocated money market account is a taxable account, whereas the retirement account is tax-deferred. The unexpected needs account requires liquidity (in case of unexpected needs), so it is better suited for shorter-term positions. Given the ages of Young's two daughters, now 17 and 20, the education account is most likely currently funding college expenses and will be for the next several years. Accordingly, it needs to be invested in highly liquid assets to cover these costs.'''),
]

used = set()
for a, b, _ in R:
    assert not used.intersection(range(a, b + 1)), (a, b)
    used.update(range(a, b + 1))
for a, b, replacement in sorted(R, reverse=True):
    chunks[a:b + 1] = [replacement]

text = '\n\n'.join(chunks)
assert '/tmp/cfa_docx_conversion/core1qa/media/' not in text
text = text.replace(r'\usepackage{longtable,booktabs}',
                    r'\usepackage[margin=0.8in]{geometry}' + '\n' +
                    r'\usepackage{longtable,booktabs,array}' + '\n' +
                    r'\setlength{\tabcolsep}{3pt}')

def fixed_width_columns(m):
    n = len(m.group(1))
    col = r'>{\raggedright\arraybackslash}p{' + f'{0.88 / n:.5f}' + r'\textwidth}'
    return r'\begin{longtable}[]{@{}*{' + str(n) + '}{' + col + r'}@{}}'

text, tables = re.subn(r'\\begin\{longtable\}\[\]\{@\{\}([lcr]+)@\{\}\}', fixed_width_columns, text)
text, hyphens = re.subn(r'([A-Za-z]+)-\n\n([a-z]+)', r'\1\2', text)
text = text.replace(r'\emph{Original table layout (PDF p. 42)}' + '\n\n', '', 1)
dest = (ROOT / 'extracted_files' / 'Core 1 Asset Allocation 题库.tex')
dest.write_text(text)
print('Core 1 DOCX:', len(text), 'characters,', tables, 'tables,', hyphens, 'repaired hyphenations')
