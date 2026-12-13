"""Page-scoped screenshot corrections for Pathway PDF source pages 114--170.

Run after fix_pathway_lineproof.py. Corrections are idempotent and limited to the
specified original-page sections. All replacements were visually checked against
embedded images in the source PDF.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DEST = ROOT / 'extracted_files/Pathway-Portfolio Management 笔记.tex'
s = DEST.read_text(encoding='utf-8')


def replace(page, old, new):
    global s
    anchor = rf'\section*{{Original page {page}}}'
    start = s.index(anchor)
    end = s.find(r'\clearpage', start)
    if end < 0:
        end = len(s)
    block = s[start:end]
    if old in block and (not new or new not in block or old not in new):
        assert block.count(old) == 1, (page, old[:80])
        block = block.replace(old, new)
    else:
        assert not new or new in block, (page, old[:80])
    s = s[:start] + block + s[end:]


replace(116, r'''\begin{center}\footnotesize
\begin{tabular}{p{.20\linewidth}p{.20\linewidth}p{.24\linewidth}p{.24\linewidth}}
\hline
Quoted margin (QM) & Discount margin (DM) & Zero-discount margin (Z-DM) & Zero-volatility spread (Z-spread)\\\hline
Floating-rate note & Floating-rate note & Floating-rate note & Fixed-rate bond\\
Point versus point & Point versus point & Curve versus curve & Curve versus curve\\
Unchanged & May change & May change & May change\\
 & Assumes a flat MRR zero curve & Based on MRR forward curve & Based on spot-rate curve\\
Does not capture changes in credit risk over time & Assumes flat MRR zero curve & More complex calculation; yield spread does not match FRN cash flows & Spot rates \(z_i\) derived from the yield curve\\\hline
\end{tabular}
\end{center}''', r'''\begin{center}\footnotesize
\begin{tabular}{p{.20\linewidth}p{.20\linewidth}p{.24\linewidth}p{.24\linewidth}}
\hline
Quoted margin (QM) & Discount margin (DM) & Zero-discount margin (Z-DM) & Zero-volatility spread (Z-spread)\\\hline
\multicolumn{3}{l}{Floating-rate note} & Fixed-rate bond\\
\multicolumn{2}{l}{Point versus point} & \multicolumn{2}{l}{Curve versus curve}\\
Unchanged & \multicolumn{3}{l}{May change}\\
 & & Based on MRR forward curve & Based on spot-rate curve\\
 & & \multicolumn{2}{p{.48\linewidth}}{Spot rates \(z_i\) derived from the yield curve for the Z-spread}\\
Does not capture changes in credit risk over time & Assumes a flat MRR zero curve & More complex calculation; yield spread does not match FRN cash flows & \\\hline
\end{tabular}
\end{center}''')

replace(118, r'{\small\noindent • Ais correct.\par}', r'{\small\noindent • A is correct.\par}')
replace(121, '{\\small\\noindent 。\\par}\n{\\small\\noindent 。\\par}\n', '')
replace(127, r'Rating & Current OAS & Expected $\Delta$OAS & EffSpreadDur & Expected loss & Expected excess return', r'Rating & Current OAS & Expected $\Delta$OAS & EffSpreadDur & Expected loss (POD $\times$ LGD) & Expected excess return')
replace(127, r'Expected excess return is approximately \(\mathrm{OAS}_0-\mathrm{EffSpreadDur}\,\Delta\mathrm{OAS}-\mathrm{POD}\times\mathrm{LGD}\).', r'Expected excess return over a holding period is approximately \(\mathrm{Spread}_0\times t-\mathrm{EffSpreadDur}\times\Delta\mathrm{Spread}-\mathrm{POD}\times\mathrm{LGD}\times t\). For this 12-month example, \(t=1\).')
replace(134, r'\textbf{Options on CDS indexes.}', r'\textbf{Options on CDS indexes.} 批注：即 option on CDS，买入一个权利，未来可以进入 CDS 合约。')
replace(134, 'Payer option & Buyer pays', 'Payer option on CDS index & Buyer pays')
replace(134, 'Receiver option & Buyer pays', 'Receiver option on CDS index & Buyer pays')
replace(140, r'\textbf{Solution 1: no spread change.} Expected excess spread is initial OAS less expected loss:', r'\textbf{Solution 1: no spread change.} The source formula is \(\mathrm{Spread}_0\times t-\mathrm{EffSpreadDur}\times\Delta\mathrm{Spread}-\mathrm{POD}\times\mathrm{LGD}\times t\). Here \(t=1\) and \(\Delta\mathrm{Spread}=0\), so expected excess spread is initial OAS less expected loss:')
replace(140, r'\textbf{Solution 2: economic downturn.} Excess spread is \(\mathrm{OAS}_0-\mathrm{EffSpreadDur}\,\Delta\mathrm{OAS}-\mathrm{new\ expected\ loss}\):', r'\textbf{Solution 2: economic downturn.} The source formula is \(\mathrm{Spread}_0\times t-\mathrm{EffSpreadDur}\times\Delta\mathrm{Spread}-\mathrm{POD}\times\mathrm{LGD}\times t\). With \(t=1\), excess spread is \(\mathrm{OAS}_0-\mathrm{EffSpreadDur}\times\Delta\mathrm{OAS}-\mathrm{new\ expected\ loss}\):')
replace(146, r'{\small\noindent Shift exposure from an A rated tranche', r'{\small\noindent A. Shift exposure from an A rated tranche')
replace(146, r'{\small\noindent Increase exposure to an A rated CDO', r'{\small\noindent B. Increase exposure to an A rated CDO')
replace(146, r'{\small\noindent Increase exposure to an A rated MBS', r'{\small\noindent C. Increase exposure to an A rated MBS')
replace(146, r'{\small\noindent Cis correct.\par}', r'{\small\noindent C is correct.\par}')
replace(149, r'{\small\noindent Cis correct\par}', r'{\small\noindent C is correct\par}')
replace(156, r'TWAP & Passive funds that want to exclude potential trade outliers', r'TWAP & Passive funds that want to exclude potential trade outliers (unable to participate in those outliers)')
replace(162, 'Scheduled algorithms & Small & Liquid & Less', 'Scheduled algorithms (按部就班) & Small & Liquid & Less')
replace(162, 'Liquidity-seeking & Large & Less liquid & Higher', 'Liquidity-seeking (伺机而动) & Large & Less liquid & Higher')
replace(162, 'Arrival-price algorithms & Small & Liquid & Aggressive', 'Arrival-price algorithms (尽快交易) & Small & Liquid & Aggressive')
replace(162, 'Dark strategies & Large & Illiquid & Less', 'Dark strategies (偷偷交易) & Large & Illiquid & Less')
replace(162, 'Smart order routers (SORs) & Small & Any & N/A', 'Smart order routers (SORs, 智能比价) & Small & Any & N/A')
replace(164, r'{\small\noindent EXample:\par}', r'{\small\noindent Example:\par}')

DEST.write_text(s, encoding='utf-8')
print('Proofread Pathway structured screenshots on source pages 114--170')
