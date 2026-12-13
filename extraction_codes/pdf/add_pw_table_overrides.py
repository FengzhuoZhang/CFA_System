import json
from pathlib import Path
p=Path(__file__).resolve().parent / 'ocr_data' / 'pw_formula_overrides.json'
d=json.loads(p.read_text())
d['pw_p107_i1.png']=r'''\textbf{Credit spread curves.} Credit spread curve changes are broadly driven by the credit cycle.
\begin{center}\scriptsize
\begin{tabular}{p{.16\linewidth}p{.16\linewidth}p{.16\linewidth}p{.16\linewidth}p{.16\linewidth}}
 & Early expansion (recovery) & Late expansion & Peak & Contraction (recession) \\\hline
Economic activity & Stable & Accelerating & Decelerating & Declining \\
Corporate profitability & Rising & Peak & Stable & Falling \\
Corporate leverage & Falling & Stable & Rising & Peak \\
Corporate defaults & Peak & Falling & Stable & Rising \\
Credit spread level & Stable & Falling & Rising & Peak \\
Credit spread slope & Stable for high grade; inverted for low ratings & Steeper for both higher and lower ratings & Steeper for both higher and lower ratings & Flatter for high grade; inverted for low ratings \\
\end{tabular}
\end{center}'''
d['pw_p131_i1.png']=r'''\begin{center}
\begin{tabular}{p{.38\linewidth}cp{.38\linewidth}}
\textbf{BM} & $\leftrightarrow$ & \textbf{BY} \\\hline
Protection buyer & & Protection seller \\
Short position in credit risk & & Long position in credit risk \\
Short risky bonds & & Long risky bonds \\
\end{tabular}
\end{center}'''
p.write_text(json.dumps(d,ensure_ascii=False,indent=2))
