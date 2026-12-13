from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
import re
p=Path('/tmp/cfa_docx_conversion/docx_core3/out.tex')
chunks=p.read_text().split('\n\n')
R=[
(38,41,r'\[\text{Sortino ratio}=\frac{\text{average portfolio return}-\mathrm{MAR}}{\text{target semideviation}}\]'),
(43,45,r'\[\text{Target semideviation}=\frac{8.20\%-5.00\%}{0.87}=3.678\%\approx3.68\%\]'),
(695,696,''),
(702,707,r'\[\begin{aligned}r_A&=\frac{85.3-74.9-7.5}{74.9+7.5(0.613)}=\frac{2.9}{79.5}=0.0365=3.65\%,\\r_B&=\frac{109.8-127.6-(-15)-(-5)}{127.6+(-15)(0.742)+(-5)(0.387)}=\frac{2.2}{114.535}=0.0192=1.92\%,\\r_C&=\frac{128.4-110.4-15}{110.4+15(0.387)}=\frac{3}{116.205}=0.0258=2.58\%.\end{aligned}\]'),
(734,735,r'\[r_{\mathrm{Comp}}=\frac{323.5-312.9-(-15+7.5+10)}{312.9+(-15)(0.742)+7.5(0.613)+10(0.387)}=0.0261=2.61\%\]')
]
used=set()
for a,b,_ in R:
    if used.intersection(range(a,b+1)): raise RuntimeError('overlap')
    used.update(range(a,b+1))
for a,b,s in sorted(R,reverse=True): chunks[a:b+1]=[s] if s else []
s='\n\n'.join(chunks)
if '/tmp/cfa_docx_conversion/docx_core3/media/' in s: raise RuntimeError('missing image transcription')
s=s.replace(r'\usepackage{longtable,booktabs}',r'\usepackage[margin=0.8in]{geometry}'+'\n'+r'\usepackage{longtable,booktabs,array}'+'\n'+r'\setlength{\tabcolsep}{3pt}')
def repl(m):
    n=len(m.group(1));frac=0.88/n
    col=r'>{\raggedright\arraybackslash}p{'+f'{frac:.5f}'+r'\textwidth}'
    return r'\begin{longtable}[]{@{}*{'+str(n)+'}{'+col+r'}@{}}'
s,num=re.subn(r'\\begin\{longtable\}\[\]\{@\{\}([lcr]+)@\{\}\}',repl,s)
s,hyphens=re.subn(r'([A-Za-z]+)-\n\n([a-z]+)',r'\1\2',s)
s=s.replace(r'\emph{Original table layout (PDF p. 130)}'+'\n\n','',1)
(ROOT / 'extracted_files' / 'Core 3 Performance Measurement 题库.tex').write_text(s)
print('Core 3 DOCX:',len(s),'chars',num,'tables',hyphens,'repaired line hyphenations')
