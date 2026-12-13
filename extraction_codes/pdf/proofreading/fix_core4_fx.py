from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
import re

p = ROOT / 'extracted_files' / 'Core 4 Derivatives and Risk Management 笔记.tex'
s = p.read_text()
marker = r'\medskip\noindent\textit{Embedded material from the original page:}\par'

def replace_ocr(page, occurrence, replacement):
    global s
    page_start = s.index(r'\section*{Original page ' + str(page) + '}')
    page_end = s.find(r'\clearpage', page_start)
    if page_end < 0:
        page_end = len(s)
    segment = s[page_start:page_end]
    positions = [m.start() for m in re.finditer(re.escape(marker), segment)]
    assert len(positions) > occurrence, (page, len(positions))
    start = positions[occurrence] + len(marker)
    old = re.match(r'(?:\n\{\\small\\noindent [^\n]*\\par\})+', segment[start:])
    assert old, page
    end = start + len(old.group())
    segment = segment[:start] + '\n' + replacement + segment[end:]
    s = s[:page_start] + segment + s[page_end:]

replace_ocr(47, 0, r'''\textbf{FX swap example.} A Hong Kong-based manager (BM) has a European stock that was worth €8,000,000 one year ago. BM hedged the foreign-currency risk with a short position of €8,000,000 on a HKD/EUR forward contract. The contract is coming due, but BM does not want to sell the stock, so she uses FX swaps to roll the hedge forward three months. The EUR value of the stock has increased, and BM expects the HKD/EUR rate to decrease.
\begin{center}\small
\begin{tabular}{lcc}
\hline
Currency pair & Spot rate & Three-month forward points\\\hline
HKD/EUR & 9.0200--9.0210 & 173--176\\\hline
\end{tabular}
\end{center}
\noindent\textit{Annotated interpretation:} The spot leg buys EUR against HKD to settle the existing short forward. The three-month leg sells EUR against HKD; its amount can differ from the spot-leg amount because the stock value has increased and BM expects EUR depreciation.''')

table = r'''\begin{center}\small
\begin{tabular}{lcc}
\hline
 & One month ago & Today\\\hline
Value of assets (MXN) & 10,000,000 & 9,500,000\\
MXN/GBP spot rate (bid--offer) & 29.0500 / 29.0580 & 27.5985 / 28.0065\\
One-month forward points (bid--offer) & 1,475 / 1,510 & 1,500 / 1,536\\
Two-month forward points (bid--offer) & 2,590 / 2,650 & 2,640 / 2,700\\\hline
\end{tabular}
\end{center}'''

replace_ocr(49, 1, r'''\textbf{Hedge rebalancing and roll-yield example.} The same market data are repeated on the source slide:
''' + table + r'''
\noindent\textbf{2.} To rebalance the hedge today, the firm would most likely need to: (A) buy MXN 500,000 spot; (B) buy MXN 500,000 forward; or (C) sell MXN 500,000 forward. The original forward still has one month until delivery; the annotated answer is \textbf{B}, buying MXN 500,000 forward.

\noindent\textbf{3.} Given the data in the table, the roll yield on this hedge at the forward contracts' maturity date is most likely to be: (A) zero; (B) negative; or (C) positive. The annotated answer is \textbf{B}, negative, because the forward points are positive.''')

replace_ocr(49, 0, r'''\textbf{Forward hedge example.} A UK-based investor (BY) holds an MXN-denominated asset. One month ago, BY fully hedged it using a two-month MXN/GBP forward contract.
''' + table + r'''
\noindent\textbf{1.} One month ago, BY most likely sold: (A) MXN 9,500,000 at MXN/GBP 19.6635; (B) MXN 10,000,000 at MXN/GBP 29.3090; or (C) MXN 10,000,000 at MXN/GBP 29.3230. The annotated answer is \textbf{C}: 29.0580 + 2,650/10,000 = 29.3230.''')

p.write_text(s)
print('Corrected FX quote and forward-point tables on source pages 47 and 49')
