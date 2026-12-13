"""Scale two styled Pathway tables that exceed the printable width.

Run after the screenshot styling passes. This changes only tabular sizing;
the table cells and all source text remain byte-for-byte the same.
"""

from pathlib import Path

from style_pathway_screenshots_more import on_page


ROOT = Path(__file__).resolve().parents[3]
TARGET = ROOT / "extracted_files/Pathway-Portfolio Management 笔记.tex"
MARKER = "% Pathway styled tables scaled to printable width"


def main() -> None:
    content = TARGET.read_text(encoding="utf-8")
    if MARKER in content:
        return
    changes = (
        (48, "\\begin{tabular}{lrrrrr}\n",
         "\\resizebox{\\linewidth}{!}{\\begin{tabular}{lrrrrr}\n"),
        (48, "Net short & 40 & 100 & 160 & 140 & -60\\\\\\hline\n\\end{tabular}",
         "Net short & 40 & 100 & 160 & 140 & -60\\\\\\hline\n\\end{tabular}}"),
        (130, "\\begin{tabular}{p{.39\\linewidth}p{.47\\linewidth}}\n",
         "\\resizebox{\\linewidth}{!}{\\begin{tabular}{p{.39\\linewidth}p{.47\\linewidth}}\n"),
        (130, "\\end{tabular}\n\\end{center}", "\\end{tabular}}\n\\end{center}"),
    )
    for page, before, after in changes:
        content = on_page(content, page, before, after)
    content = content.replace(r"\begin{document}", MARKER + "\n" + r"\begin{document}", 1)
    TARGET.write_text(content, encoding="utf-8")


if __name__ == "__main__":
    main()
