from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
path = ROOT / 'extracted_files' / 'Pathway-Portfolio Management 题库.tex'
text = path.read_text()

def replace_table(begin: str, replacement: str) -> None:
    global text
    assert text.count(begin) == 1, begin
    start = text.index(begin)
    end = text.index(r'\end{longtable}', start) + len(r'\end{longtable}')
    text = text[:start] + replacement + text[end:]

replace_table(
    r'\begin{longtable}[]{@{}*{9}{>{\raggedright\arraybackslash}p{0.09778\textwidth}}@{}}',
    r'''\begin{longtable}[]{@{}*{7}{>{\raggedright\arraybackslash}p{0.125\textwidth}}@{}}
\toprule
\endhead
& & \multicolumn{2}{c}{\textbf{US Large-Cap Core Portfolio}} & \multicolumn{2}{c}{\textbf{Large-Cap Benchmark}} & \textbf{Attribution Analysis}\tabularnewline
\textbf{Sector} & \textbf{Sector return (A)} & \textbf{Portfolio weight (B)} & \textbf{Portfolio contribution (C)} & \textbf{Benchmark weight (D)} & \textbf{Benchmark contribution (E)} & \textbf{Difference (F)}\tabularnewline
Information technology & 10.75\% & 18.71\% & 2.01\% & 19.06\% & 2.05\% & −0.04\%\tabularnewline
Consumer staples & 12.31\% & 16.52\% & 2.03\% & 16.10\% & 1.98\% & 0.05\%\tabularnewline
Energy & 8.63\% & 9.38\% & 0.81\% & 9.53\% & 0.82\% & −0.01\%\tabularnewline
Utilities & −3.92\% & 8.76\% & −0.34\% & 8.25\% & −0.32\% & −0.02\%\tabularnewline
Financials & 7.05\% & 6.89\% & 0.49\% & 6.62\% & 0.47\% & 0.02\%\tabularnewline
\bottomrule
\end{longtable}''',
)
replace_table(
    r'\begin{longtable}[]{@{}*{8}{>{\raggedright\arraybackslash}p{0.11000\textwidth}}@{}}',
    r'''\begin{longtable}[]{@{}*{7}{>{\raggedright\arraybackslash}p{0.125\textwidth}}@{}}
\toprule
\endhead
& \multicolumn{3}{c}{\textbf{Factor Exposure}} & \multicolumn{3}{c}{\textbf{Factor Risk Contribution}}\tabularnewline
\textbf{Factor} & \textbf{Exposure X} & \textbf{Exposure Y} & \textbf{Exposure Z} & \textbf{Risk contribution X} & \textbf{Risk contribution Y} & \textbf{Risk contribution Z}\tabularnewline
Market & 1.07 & 0.84 & 1.08 & 103\% & 82\% & 104\%\tabularnewline
Size & −0.13 & 0.15 & −0.12 & −2\% & 7\% & −3\%\tabularnewline
Value & 0.04 & 0.30 & 0.05 & −5\% & 18\% & −6\%\tabularnewline
Momentum & 0.08 & 0.02 & 0.07 & 7\% & −3\% & 7\%\tabularnewline
Quality & 0.10 & 0.35 & 0.11 & −4\% & −21\% & −5\%\tabularnewline
Unexplained & --- & --- & --- & 1\% & 17\% & 3\%\tabularnewline
Total & n/a & n/a & n/a & 100\% & 100\% & 100\%\tabularnewline
\bottomrule
\end{longtable}''',
)

path.write_text(text)
print('Proofread two dense Pathway numeric tables')
