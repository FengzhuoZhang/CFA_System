from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]

p = ROOT / 'extracted_files' / 'Core 4 Derivatives and Risk Management 笔记.tex'
s = p.read_text()
s = s.replace(r'\graphicspath{{pictures/}{processed_files/pictures/}}',
              r'\graphicspath{{pictures/}{extracted_files/pictures/}}')
marker = r'\medskip\noindent\textit{Embedded material from the original page:}\par'

def replace_between(page, start_anchor, end_anchor, replacement, occurrence=0):
    global s
    page_start = s.index(r'\section*{Original page ' + str(page) + '}')
    page_end = s.find(r'\clearpage', page_start)
    if page_end < 0: page_end = len(s)
    seg = s[page_start:page_end]
    pos = -1
    for _ in range(occurrence + 1):
        pos = seg.index(start_anchor, pos + 1)
    end = len(seg) if end_anchor is None else seg.index(end_anchor, pos + len(start_anchor))
    seg = seg[:pos] + replacement + seg[end:]
    s = s[:page_start] + seg + s[page_end:]

replace_between(18, marker, None, r'''\medskip\noindent\textit{Call premiums from the original page:}\par
\begin{center}\small
\begin{tabular}{lr}
\hline
Strike price & Premium\\\hline
\$40 & \$10.50\\
\$50 & \$1.91\\\hline
\end{tabular}
\end{center}
''')

replace_between(19, marker, marker, r'''\medskip\noindent\textit{Bull-spread profits from the original page:}\par
\begin{center}\small
\begin{tabular}{p{.29\linewidth}p{.58\linewidth}}
\hline
Stock price one month later & Profit for BM\\\hline
\$50 or higher & \$10.00 - \$1.50 + \$1.91 = \$10.41\\
\$40 or lower & \$0 - \$1.50 + \$1.91 = \$0.41\\
Between the two strike prices & For every \$1 increase up to the higher strike price, the spread's exercise value rises by \$1.\\\hline
\end{tabular}
\end{center}
\begin{center}\includegraphics[width=\linewidth,height=.56\textheight,keepaspectratio]{c4_p019_i2.png}\end{center}
''')

replace_between(23, marker, r'\subsection*{第二章', r'''\medskip\noindent\textit{Option strategy selection from the original page:}\par
\begin{center}\small
\begin{tabular}{p{.20\linewidth}p{.19\linewidth}p{.26\linewidth}p{.18\linewidth}}
\hline
Expected move in implied volatility & Bearish underlying & Trading range / neutral view & Bullish underlying\\\hline
Decrease & Write calls & Write straddle & Write puts\\
Remain unchanged & Write calls and buy puts & Calendar spread & Buy calls and write puts\\
Increase & Buy puts & Buy straddle & Buy calls\\\hline
\end{tabular}
\end{center}
''')

replace_between(28, marker, r'\noindent\hspace*{0.0mm}Basis Trading', r'''\medskip\noindent\textit{Cheapest-to-deliver example from the original page:}\par
BM has sold 10-year US Treasury bond futures and must choose which bond to deliver. The quoted futures settlement price is \$143.47 and the contract size is \$100,000.
\begin{center}\small
\begin{tabular}{lrr}
\hline
 & Bond A & Bond B\\\hline
Conversion factor & 1.03 & 0.88\\
Purchasing value & \$120,750 & \$126,500\\\hline
\end{tabular}
\end{center}
\[
\begin{aligned}
\text{Principal invoice, A}&=(143.47/100)(\$100{,}000)(1.03)=\$147{,}774,\\
\text{Principal invoice, B}&=(143.47/100)(\$100{,}000)(0.88)=\$126{,}254,\\
\text{Cost to deliver A}&=\$120{,}750-\$147{,}774=-\$27{,}024,\\
\text{Cost to deliver B}&=\$126{,}500-\$126{,}254=\$246.
\end{aligned}
\]
Bond A has the largest delivery gain (lowest cost), so it is the CTD bond.
''')

replace_between(30, marker, marker, r'''\medskip\noindent\textit{CTD bond and contract data from the original page:}\par
\begin{center}\small
\begin{tabular}{lr}
\hline
CTD bond clean price & \$128.50\\
CTD bond accrued interest & \$0.50\\
Conversion factor & 1.03\\
Contract size & \$100,000\\
Modified duration & 7.38\\\hline
\end{tabular}
\end{center}
''', occurrence=1)

replace_between(36, marker, marker, r'''\medskip\noindent\textit{Asset-allocation example from the original page:}\par
BJ plans to change a \$200 million portfolio from 75\% US stocks and 25\% US bonds to 90\% stocks and 10\% bonds. Within stocks, the current large-, mid-, and small-cap weights are 60\%, 30\%, and 10\%; the new weights are 65\%, 25\%, and 10\%. Within bonds, government and corporate weights change from 80\% and 20\% to 75\% and 25\%.
\begin{center}\small
\begin{tabular}{lrrl}
\hline
Stock & Current (\$150m) & New (\$180m) & Transaction\\\hline
Large cap & \$90m (60\%) & \$117m (65\%) & Buy \$27m\\
Mid cap & \$45m (30\%) & \$45m (25\%) & None\\
Small cap & \$15m (10\%) & \$18m (10\%) & Buy \$3m\\\hline
\end{tabular}

\begin{tabular}{lrrl}
\hline
Bonds & Current (\$50m) & New (\$20m) & Transaction\\\hline
Government & \$40m (80\%) & \$15m (75\%) & Sell \$25m\\
Corporate & \$10m (20\%) & \$5m (25\%) & Sell \$5m\\\hline
\end{tabular}
\end{center}
''', occurrence=1)

replace_between(37, marker, '{\\small\\noindent Example\\par}', r'''\medskip\noindent\textit{Transactions for the swap example:}\par
\begin{center}\small
\begin{tabular}{ll}
\hline
Stock & Transaction\\\hline
Large cap & Buy \$27 million\\
Mid cap & None\\
Small cap & Buy \$3 million\\\hline
\end{tabular}\qquad
\begin{tabular}{ll}
\hline
Bonds & Transaction\\\hline
Government & Sell \$25 million\\
Corporate & Sell \$5 million\\\hline
\end{tabular}
\end{center}
''')

p.write_text(s)
print('Updated Core 4 PDF tables and graphicspath')
