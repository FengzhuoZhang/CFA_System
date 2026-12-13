from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
import re

src = Path('/tmp/cfa_docx_conversion/docx_core2/out.tex')
chunks = src.read_text().split('\n\n')

def choices(title, selected=None, justify=None):
    names = ['Norway Model', 'Endowment Model', 'Canadian Model', 'LDI Model']
    if selected:
        names = [r'\textbf{' + name + '}' if name == selected else name for name in names]
    lines = [
        r'\begin{longtable}[]{@{}*{4}{>{\raggedright\arraybackslash}p{0.22\textwidth}}@{}}',
        r'\toprule',
        r'\multicolumn{4}{@{}p{0.88\textwidth}@{}}{\textbf{' + title + r'}}\tabularnewline',
        ' & '.join(names) + r'\tabularnewline',
        r'\bottomrule',
        r'\end{longtable}',
    ]
    if justify is not None:
        lines.append(r'\textbf{Justify your response.} ' + justify)
    return '\n'.join(lines)

R = [
    (170, 175, r'''\[
\begin{aligned}
\text{Rolldown return}
&=\frac{P_{\text{end of horizon}}-P_{\text{beginning of horizon}}}
{P_{\text{beginning of horizon}}}\\
&=\frac{\$114.00-\$117.00}{\$117.00}
\end{aligned}
\]'''),
    (185, 194, r'''\[
\begin{aligned}
r_P&=\frac{r_l(V_E+V_B)-V_Br_B}{V_E}\\
&=r_l+\frac{V_B}{V_E}(r_l-r_B)\\
&=6.20\%+\frac{\$42.00\text{ million}}{\$94.33\text{ million}}(6.20\%-2.80\%).
\end{aligned}
\]'''),
    (741, 742, ''),
    (750, 754, r'''\[
\text{Average tax rate}=\frac{650{,}000}{1{,}500{,}000}=0.4333=43.33\%.
\]
A is incorrect because it omits the tax on income above EUR~1,000,000:
\[
\frac{400{,}000}{1{,}500{,}000}=0.2667=26.67\%.
\]
C is incorrect because 50\% is the marginal tax rate in the highest income bracket.'''),
    (779, 781, choices('Identify the investment approach currently being used by the Investment Committee for managing the Fund. (circle one)', justify='')),
    (785, 787, choices('Identify the investment approach currently being used by the Investment Committee for managing the Fund. (circle one)', selected='Norway Model')),
    (809, 811, choices('Identify the new investment approach proposed by Zang for managing the Fund. (circle one)', justify='')),
    (814, 816, choices('Identify the new investment approach proposed by Zang for managing the Fund. (circle one)', selected='Endowment Model', justify='The new investment approach proposed by Zang is the endowment model. This model is characterized by significant active management, a high allocation to alternative investments, and externally managed assets (which distinguishes it from the Canadian model, an approach that relies more on internally managed assets).')),
    (970, 970, r'''\textbf{Answer: Below Average.} Justifications:
\begin{enumerate}
\item The plan is underfunded, and the discount rate being used is fairly aggressive. The DB plan already has a deficit, despite regular contributions, and is suffering from investment losses. The discount rate is already aggressive and should not be increased to lower the contribution.
\item The uncertain financial condition of the company. The uncertain condition of Antiliaro may constrain its ability to make contributions to the DB plan. Lack of earnings growth and increasing debt on the balance sheet over the last few years imply below-average risk tolerance.
\item The plan suffers from investment losses. Often, investment losses can lead a DB plan to take on more investment risk to achieve higher returns, but the other constraints, such as the plan's underfunded status and the company's financial condition, prevent this approach.
\item The older age of employees necessitates liquidity. The average employee age is 50 years, and the company has many retirees because of its longevity. These characteristics generate a need for liquidity, which lowers the amount of risk the plan can assume.
\item The high correlation between the operating results of Antiliaro and pension asset returns lowers the risk tolerance of the pension plan. The high correlation between the operating results of Antiliaro and the pension asset returns suggests a low risk tolerance. If Antiliaro is performing poorly as a company, this will constrain its ability to make additional contributions that may be necessary to address the shortfall in the pension's funding.
\end{enumerate}'''),
    (977, 980, r'''\[
\begin{aligned}
D_E^*&=\left(\frac{A}{E}\right)D_A^*-
\left(\frac{A}{E}-1\right)D_L^*\left(\frac{\Delta i}{\Delta y}\right)\\
&=\left(\frac{1}{0.10}\right)(2.10)-
\left(\frac{1}{0.10}-1\right)(1.90)(0.65)\\
&=9.89\text{ years}.
\end{aligned}
\]'''),
    (1135, 1142, r'''\[
\begin{aligned}
\text{Effective spread}
&=2(\text{trade price}-\text{midpoint of market at time of order entry}),\\
\text{Effective spread of Trade 1}&=2(\$41.50-\$41.475)=\$0.05,\\
\text{Effective spread of Trade 2}&=2(\$41.75-\$41.74)=\$0.02,\\
\text{Average effective spread}&=\frac{\$0.05+\$0.02}{2}=\$0.035.
\end{aligned}
\]'''),
]

used = set()
for a, b, _ in R:
    assert not used.intersection(range(a, b + 1)), (a, b)
    used.update(range(a, b + 1))
for a, b, replacement in sorted(R, reverse=True):
    chunks[a:b + 1] = [replacement] if replacement else []

text = '\n\n'.join(chunks)
assert '/tmp/cfa_docx_conversion/docx_core2/media/' not in text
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
text = text.replace('€;98.45', '€98.45')
text = re.sub(
    r'(?m)^\+ Rolldown return & .*?\\tabularnewline$',
    lambda _: r'+ Rolldown return & \((P_{\mathrm{end}}-P_{\mathrm{begin}})/P_{\mathrm{begin}}\) & (€98.62 − €98.45)/€98.45 = 0.17\%\tabularnewline',
    text,
)
text = text.replace(
    r'\begin{longtable}[]{@{}*{8}{>{\raggedright\arraybackslash}p{0.11000\textwidth}}@{}}',
    r'\begin{longtable}[]{@{}>{\raggedright\arraybackslash}p{0.150\textwidth}*{7}{>{\raggedright\arraybackslash}p{0.104\textwidth}}@{}}',
)
dest = (ROOT / 'extracted_files' / 'Core 2 Portfolio Construction 题库.tex')
dest.write_text(text)
print('Core 2 DOCX:', len(text), 'characters,', tables, 'tables,', hyphens, 'repaired hyphenations')
