"""Page-scoped visual corrections to Core 3 embedded-image OCR.

Run after proofread_core123_tables.py. The native PDF text is compared separately
against each Source page block; this script corrects the remaining text images.
"""

from pathlib import Path

DEST = Path(__file__).resolve().parents[3] / 'extracted_files/Core 3 Performance Measurement 笔记.tex'
s = DEST.read_text(encoding='utf-8')

old = r'\noindent @ Extension\par'
new = r'\noindent Extension\par'
assert old in s or new in s
s = s.replace(old, new)

start = s.index(r'\paragraph*{Text from source image 42 (page 40)}')
end = s.index(r'\endgroup', start) + len(r'\endgroup')
replacement = r'''\paragraph*{Text from source image 42 (page 40)}
\noindent\textbf{Answer: Modified Dietz and modified IRR methods.}\par
\[
\begin{aligned}
r_{\mathrm{ModDietz}}&=\frac{110{,}550-100{,}000-10{,}000}
 {100{,}000+10{,}000(25/30)}=0.51\%,\\
110{,}550&=10{,}000(1+r)^{25/30}+100{,}000(1+r),\\
r&=0.51\%.
\end{aligned}
\]'''
s = s[:start] + replacement + s[end:]

DEST.write_text(s, encoding='utf-8')
print('Proofread Core 3 screenshot text on source pages 13 and 40')
