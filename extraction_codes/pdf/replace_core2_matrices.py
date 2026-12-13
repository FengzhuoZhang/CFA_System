from pathlib import Path
import re
ROOT = Path(__file__).resolve().parents[2]
tex=ROOT / 'extracted_files' / 'Core 2 Portfolio Construction 笔记.tex'
s=tex.read_text()
rows=[
('Fixed income and credit','Governments','','M','H','H'),
('','Inflation-linked','','M','H','H/M'),
('','Investment-grade credit','','M','H','M'),
('','High-yield credit','','H','M',''),
('','Private credit','','H','M',''),
('Equities','Public equity','H','M','',''),
('','Private equity','H','M','M',''),
('Real estate','Public real estate','M','H','M',''),
('','Private real estate','M','H','M',''),
('Real assets','Public real assets (energy, metal, etc.)','','','H',''),
('','Private real assets (timber, etc.)','H','H','H',''),
('Hedge funds','Absolute return','','M','H',''),
('','Equity long/short','','','M',''),
]
spec=r'|p{25mm}|p{40mm}|>{\centering\arraybackslash}p{17mm}|>{\centering\arraybackslash}p{14mm}|>{\centering\arraybackslash}p{27mm}|>{\centering\arraybackslash}p{14mm}|'
header=r'\textbf{Asset class} &  & \textbf{Capital growth} & \textbf{Income} & \textbf{Diversifying public equities} & \textbf{Safety} \\'
def table(blank):
    lines=[r'\begingroup',r'\footnotesize',r'\setlength{\tabcolsep}{2pt}',r'\renewcommand{\arraystretch}{1.05}',r'\noindent\begin{tabular}{'+spec+'}',r'\hline',header,r'\hline']
    for row in rows:
        vals=row[:2]+(('',)*4 if blank else row[2:])
        lines.append(' & '.join(vals)+r' \\ \hline')
    lines.extend([r'\end{tabular}\par',r'\endgroup'])
    return '\n'.join(lines)
patterns=[
 (r'\\medskip\s*\\paragraph\*\{Visual from source page 26\}\s*\\begin\{center\}\s*\\includegraphics\[[^]]*\]\{pictures/core2-page026-image021\.png\}\s*\\end\{center\}',r'\clearpage'+'\n'+r'\noindent\textbf{Asset class roles from source page 26}\par'+'\n'+table(False)),
 (r'\\paragraph\*\{Visual from source page 26\}\s*\\begin\{center\}\s*\\includegraphics\[[^]]*\]\{pictures/core2-page026-image022\.png\}\s*\\end\{center\}',''),
]
for pat,rep in patterns:
    s,n=re.subn(pat,lambda m:rep,s,count=1)
    if n!=1:raise RuntimeError(f'expected one replacement, got {n}')
s=s.replace(r'\end{tabular}\par'+'\n'+r'\endgroup'+'\n\n'+r'\clearpage'+'\n'+r'\subsection*{Source page 27}',
            r'\end{tabular}\par'+'\n'+r'\endgroup'+'\n'+r'\clearpage'+'\n'+r'\subsection*{Source page 27}',1)
tex.write_text(s)
for name in ['core2-page026-image021.png','core2-page026-image022.png']:
    (tex.parent/'pictures'/name).unlink()
print('Replaced two screenshot layers with one editable table')
