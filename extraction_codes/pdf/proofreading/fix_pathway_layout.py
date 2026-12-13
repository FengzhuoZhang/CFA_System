"""Keep long proofread Pathway equations and the spread table within the page.

This changes TeX layout only; the source numbers and wording are unchanged.
Run after the other Pathway proofreading postprocessors.
"""

from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
TARGET = ROOT / 'extracted_files/Pathway-Portfolio Management 笔记.tex'


def replace_once(content: str, old: str, new: str) -> str:
    if new in content:
        return content
    if content.count(old) != 1:
        raise RuntimeError(f'Expected one Pathway layout block; found {content.count(old)}')
    return content.replace(old, new, 1)


def main() -> None:
    content = TARGET.read_text(encoding='utf-8')
    changes = (
        (
            r"""\[
(DC/FC)_0=1/1.1218,\quad (DC/FC)_2=1/1.1870,\quad
R_{\rm FX,2y}=\frac{1/1.1870}{1/1.1218}-1=-5.49\%,\quad
R_{\rm FX,annualized}=(1-5.49\%)^{0.5}-1=-2.785\%.
\]""",
            r"""\[
\begin{aligned}
(DC/FC)_0&=1/1.1218,\quad (DC/FC)_2=1/1.1870,\\
R_{\rm FX,2y}&=\frac{1/1.1870}{1/1.1218}-1=-5.49\%,\\
R_{\rm FX,annualized}&=(1-5.49\%)^{0.5}-1=-2.785\%.
\end{aligned}
\]""",
        ),
        (
            r"""\[
E(R_1)=(1+1.7857\%+2.4051\%)(1+2.5\%)-1=4.4513\%,\qquad
E(R_2)=(1+2.0408\%+2.4312\%)(1+2.5\%)-1=4.7332\%.
\]""",
            r"""\[
\begin{aligned}
E(R_1)&=(1+1.7857\%+2.4051\%)(1+2.5\%)-1=4.4513\%,\\
E(R_2)&=(1+2.0408\%+2.4312\%)(1+2.5\%)-1=4.7332\%.
\end{aligned}
\]""",
        ),
        (
            r"""\[
MV_A=\text{€}100{,}000{,}000(0.95+0.015)=\text{€}96{,}500{,}000,\qquad
MV_B=\text{€}200{,}000{,}000(0.97+0.02)=\text{€}198{,}000{,}000.
\]""",
            r"""\[
\begin{aligned}
MV_A&=\text{€}100{,}000{,}000(0.95+0.015)=\text{€}96{,}500{,}000,\\
MV_B&=\text{€}200{,}000{,}000(0.97+0.02)=\text{€}198{,}000{,}000.
\end{aligned}
\]""",
        ),
        (
            r'\begin{tabular}{p{.17\linewidth}p{.23\linewidth}p{.19\linewidth}p{.17\linewidth}p{.16\linewidth}}',
            r'\begin{tabular}{p{.15\linewidth}p{.21\linewidth}p{.17\linewidth}p{.15\linewidth}p{.14\linewidth}}',
        ),
    )
    for old, new in changes:
        content = replace_once(content, old, new)
    TARGET.write_text(content, encoding='utf-8')


if __name__ == '__main__':
    main()
