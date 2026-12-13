"""Restore verbatim text in Pathway PDF screenshot tables on pages 1–64.

Run after fix_pathway_lineproof.py. Each replacement is scoped to an original
page and embedded-image position; the anchors guard against silent drift.
"""

from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[3]
TEX = ROOT / 'extracted_files/Pathway-Portfolio Management 笔记.tex'
text = TEX.read_text(encoding='utf-8')
MARKER = re.compile(r'\\medskip\\noindent\\textit\{(?:Embedded material|Figure) from the original page:\}\\par')
END = re.compile(r'(?:\\medskip\\noindent\\textit\{|\\noindent\\hspace\*\{|\\subsection\*\{|\\clearpage|\\end\{document\})')


def replace_block(page: int, image_index: int, anchor: str, replacement: str) -> None:
    global text
    start_page = text.index(r'\section*{Original page ' + str(page) + '}')
    end_page = text.find(r'\clearpage', start_page)
    if end_page < 0:
        end_page = len(text)
    section = text[start_page:end_page]
    markers = list(MARKER.finditer(section))
    if image_index >= len(markers):
        raise AssertionError(f'Page {page}: image index {image_index} not found')
    start = markers[image_index].end()
    next_boundary = END.search(section, start)
    end = next_boundary.start() if next_boundary else len(section)
    old = section[start:end]
    if replacement.strip() in old:
        return
    if anchor not in old:
        raise AssertionError(f'Page {page}, image {image_index + 1}: missing anchor {anchor!r}')
    section = section[:start] + '\n' + replacement.strip() + '\n' + section[end:]
    text = text[:start_page] + section + text[end_page:]


replace_block(1, 0, 'Growth & High-performing companies', r'''
\begin{center}\footnotesize
\begin{tabular}{p{.16\linewidth}p{.75\linewidth}}
\hline
Factor & Description\\\hline
Growth & Growth stocks are generally associated with high-performing companies with an above-average net income growth rate and high P/Es.\\
Value (HML) & Value stocks are generally associated with mature companies that have stable net incomes or are experiencing a cyclical downturn. Value stocks frequently have low price-to-book and price-to-earnings ratios as well as high dividend yields.\\
Size (SMB) & A tilt toward smaller size involves buying stocks with low float-adjusted market capitalization.\\
Yield & Yield is identified as dividend yield relative to other stocks. High dividend-yielding stocks may provide excess returns in low interest rate environments.\\
Momentum (WML) & Momentum attempts to capture further returns from stocks that have experienced an above-average increase in price during the prior period.\\
Quality & Quality stocks might include those with consistent earnings and dividend growth, high cash flow to earnings, and low debt-to-equity ratios.\\
Volatility & Low volatility is desired by investors seeking to lower their downside risk. Volatility is often measured as the standard deviation of stock returns.\\\hline
\end{tabular}
\end{center}
\noindent\textit{Annotations:} Yield: 指 dividend yield (D/P). Quality: 指盈利质量.\par
''')

replace_block(12, 0, 'Style & Subjective & Objective', r'''
\begin{center}\footnotesize
\begin{tabular}{p{.22\linewidth}p{.33\linewidth}p{.33\linewidth}}
\hline
 & Fundamental & Quantitative\\\hline
Style & Subjective & Objective\\
Decision-making process & Discretionary & Systematic, non-discretionary\\
Primary resources & Human skill, experience, judgment & Expertise in statistical modeling\\
Information used & Research (company/industry/economy) & Data and statistics\\
Analysis focus & Conviction (high depth) in stock-, sector-, or region-based selection & A selection of variables, subsequently applied broadly over a large number of securities\\
Orientation to data & Forecast future corporate parameters and establish views on companies & Attempt to draw conclusions from a variety of historical data\\
Portfolio construction & Use judgment and conviction within permissible risk parameters & Use optimizers\\
Monitor and rebalance & Monitor continuously and may rebalance at any time & Rebalanced at regular intervals\\\hline
\end{tabular}
\end{center}
''')

replace_block(15, 0, 'Using only these data, match', r'''
\textbf{Example.}
\begin{center}\scriptsize
\resizebox{\linewidth}{!}{\begin{tabular}{lrrrrll}
\hline
Company & Price & 12-month forward EPS & 3-year EPS growth forecast & Dividend yield & Industry sector & Sector average P/E\\\hline
A & 50 & 5 & 20\% & 1\% & Industrial & 10\\
B & 56 & 2 & 2\% & 0\% & Information technology & 35\\
C & 22 & 10 & -5\% & 2\% & Consumer staples & 15\\
D & 32 & 2 & 2\% & 8\% & Utilities & 16\\\hline
\end{tabular}}
\end{center}
\noindent Handwritten P/E calculations: A = 10; B = 28; C = 2.2; D = 16.\par
Using only the information given in the table above, for each stock, determine which fundamental investment discipline would most likely be selected.
\begin{itemize}
\item Relative approach: B公司P/E为28，低于行业平均，可以利用相对价值法购入；C公司P/E虽然也低，但是EPS增速为负，才是低市盈率的原因。
\item Income investing: D公司的Dividend yield最高，符合income investing。
\item GARP: 看中高增长，且当前的价格是合理的，符合条件的是A公司。
\item Deep-value approach: 还剩下C公司。
\end{itemize}
''')

replace_block(27, 0, 'Pearson IC versus Spearman rank IC.', r'''
\textbf{Pearson IC vs. Spearman Rank IC.}
\begin{center}\small
\begin{tabular}{lrrrr}
\hline
Stock & Factor score & Subsequent month return (\%) & Rank of factor score & Rank of return\\\hline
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
Pearson IC: -0.80\%. Spearman rank IC: 40.00\%.
''')

replace_block(29, 0, 'Style classification.', r'''
\textbf{A. Large-cap, mid-cap, and small-cap classifications.}\par
\textbf{B. Measuring growth, value, and core characteristics.}\par
Analysis starts with assigning a style score to each individual stock. The difference between the stock's growth and value scores is called the net style score.
\begin{center}\scriptsize
\begin{tabular}{p{.36\linewidth}rp{.36\linewidth}r}
\hline
Value Score Components and Weights & & Growth Score Components and Weights & \\\hline
Forward-looking measures & 50.0\% & Forward-looking measures & 50.0\%\\
Price to projected earnings & & Long-term projected earnings growth & \\
Historical measures & 50.0\% & Historical measures & 50.0\%\\
Price to book & 12.5\% & Historical earnings growth & 12.5\%\\
Price to sales & 12.5\% & Sales growth & 12.5\%\\
Price to cash flow & 12.5\% & Cash flow growth & 12.5\%\\
Dividend yield & 12.5\% & Book value growth & 12.5\%\\\hline
\end{tabular}
\end{center}
\begin{enumerate}
\item If net style score is strongly negative, the stock's style is classified as value.
\item If the result is strongly positive, the stock is classified as growth.
\item If net style score will be close to zero and the stock will be classified as core.
\end{enumerate}
''')

replace_block(29, 1, 'Z-scores for each variable', r'''
\begin{center}\footnotesize
\begin{tabular}{p{.42\linewidth}p{.42\linewidth}}
\hline
The value style & The growth style\\\hline
book-value-to-price ratio & long-term forward EPS growth rate\\
12-month forward-earnings-to-price ratio & short-term forward EPS growth rate\\
dividend yield & current internal growth rate\\
 & long-term historical EPS growth trend\\
 & long-term historical sales-per-share growth\\\hline
\end{tabular}
\end{center}
Z-scores for each variable are calculated and aggregated for each security to determine the security's overall style characteristics. For example, a stock is assigned a so-called ``value inclusion factor'' of 0.6, which means that the stock could have both value and growth characteristics and contributes to the performance of the value and growth indexes by 60\% and 40\%, respectively.
''')

# The original has top-down/bottom-up as rows and systematic/discretionary as
# columns. The first extraction transposed these labels while keeping the text.
replace_block(43, 0, 'Approaches and their use of building blocks.', r'''
\textbf{Approaches and Their Use of Building Blocks.}
\begin{center}\footnotesize
\begin{tabular}{p{.12\linewidth}p{.36\linewidth}p{.36\linewidth}}
\hline
 & Systematic & Discretionary\\\hline
Top-Down & \textbullet\ Emphasizes macro factors\par\textbullet\ Factor timing\par\textbullet\ Diversified & \textbullet\ Emphasizes macro factors\par\textbullet\ Factor timing\par\textbullet\ Diversified or concentrated depending on strategy and style\\
Bottom-Up & \textbullet\ Emphasizes security specific factors\par\textbullet\ No factor timing\par\textbullet\ Diversified & \textbullet\ Emphasizes firm specific characteristics or factors\par\textbullet\ Potential factor timing\par\textbullet\ Diversified or concentrated depending on strategy and style\\\hline
\end{tabular}
\end{center}
''')

replace_block(44, 0, 'Absolute framework & Relative framework', r'''
\begin{center}\footnotesize
\begin{tabular}{p{.27\linewidth}p{.30\linewidth}p{.30\linewidth}}
\hline
 & Absolute Framework & Relative Framework\\\hline
Objective Function & maximize Sharpe ratio & maximize information ratio\\
Constraints: sector/security weights & maximum size in portfolio & maximum deviation from benchmark\\
Constraints: risk & maximum portfolio volatility & maximum tracking error (active risk)\\
Constraints: market capitalization & maximum/minimum set by mandate & maximum/minimum set by mandate\\\hline
\end{tabular}
\end{center}
''')

replace_block(48, 0, "Chen's questions:", r'''
\textbf{Illustrative Long/Short Portfolio Structures (as a percentage of capital).}
\begin{center}\small
\begin{tabular}{lrrrrr}
\hline
 & Long Positions & Short Positions & Cash & Gross Exposure & Net Exposure\\\hline
Long only & 100 & 0 & 0 & 100 & 100\\
130/30 long extension & 130 & 30 & 0 & 160 & 100\\
Market neutral -- low risk & 50 & 50 & 100 & 100 & 0\\
Market neutral -- higher risk & 100 & 100 & 100 & 200 & 0\\
Directional -- low risk & 80 & 40 & 60 & 120 & 40\\
Net short & 40 & 100 & 160 & 140 & -60\\\hline
\end{tabular}
\end{center}
\textbf{Chen's Interesting Questions}
\begin{itemize}
\item What is the essence of ``gross exposure''? Long/short 本质上是“两阿尔法策略”，赚 long 的阿尔法，也赚 short 的阿尔法。Gross exposure 就是总的风险的暴露程度。
\item ``net exposure'' = 100(\%) -- ``cash''? 成立。
\item ``gross exposure'' + ``net exposure'' = 2 \(\times\) ``long positions''? 成立。
\end{itemize}
''')

replace_block(51, 0, 'Liability type & Amount & Timing', r'''
\begin{center}\scriptsize
\begin{tabular}{p{.09\linewidth}p{.11\linewidth}p{.11\linewidth}p{.27\linewidth}p{.29\linewidth}}
\hline
Liability Type & Amount of Cash Outlay & Timing of Cash Outlay & Examples & Measure of Interest Rate Risk\\\hline
Type I & Known & Known & Traditional fixed-income bond with no embedded options & MacDur, ModDur, money duration, and PVBP can be used to measure the interest rate sensitivity.\\
Type II & Known & Uncertain & Callable and putable bonds; term life insurance policy & Effective duration needed to estimate interest rate sensitivity.\\
Type III & Uncertain & Known & Floating rate note; inflation-protected securities & Calculated using a model for uncertain amount and/or timing of the cash flows and an initial assumption about the yield curve.\\
Type IV & Uncertain & Uncertain & Property and casualty insurance & Calculated using a model for uncertain amount and/or timing of the cash flows and an initial assumption about the yield curve.\\\hline
\end{tabular}
\end{center}
''')

replace_block(53, 0, 'BM has a single liability', r'''
BM has a single liability due in 8 years, whose present value is \$100 million. BM wants to construct a bond portfolio to payoff the obligation, and there are three bond portfolios in the following table for consideration.
\begin{center}\small
\begin{tabular}{lrrr}
\hline
 & Portfolio 1 & Portfolio 2 & Portfolio 3\\\hline
Market value & \$100 million & \$100.5 million & \$100.4 million\\
Average time to maturity & 11.2 years & 9.2 years & 9 years\\
Macaulay duration & 9.8 & 8 & 8\\
Convexity & 154.11 & 139.15 & 130\\\hline
\end{tabular}
\end{center}
''')

replace_block(64, 0, 'Multiple liabilities & Single liability', r'''
\begin{center}\small
\begin{tabular}{p{.43\linewidth}p{.43\linewidth}}
\hline
Multiple Liabilities & Single Liability\\\hline
\(MV_A\geq PV_L\) & \(MV_A\geq PV_L\)\\
\(BPV_A=BPV_L\) & \(\mathrm{MacD}_A=\mathrm{Horizon}_L=\mathrm{MacD}_L\)\\
\(C_A\underset{\text{tiny}}{>}C_L,\quad \mathrm{Dis}_A>\mathrm{Dis}_L\) & Minimizes \(C_A\) (\(C_A\to C_L\))\\\hline
\end{tabular}
\end{center}
''')

TEX.write_text(text, encoding='utf-8')
print('Restored verbatim Pathway screenshot wording on pages 1–64')
