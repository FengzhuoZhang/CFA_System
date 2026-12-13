"""Restore three remaining visible screenshot annotations and scenario cues."""

from pathlib import Path

from style_pathway_screenshots_more import on_page


ROOT = Path(__file__).resolve().parents[3]
TARGET = ROOT / "extracted_files/Pathway-Portfolio Management 笔记.tex"
MARKER = "% Pathway final screenshot scenario cues restored"


def main() -> None:
    content = TARGET.read_text(encoding="utf-8")
    if MARKER in content:
        return
    changes = (
        (107, "driven by the credit cycle", r"driven by the \textbf{credit cycle}"),
        (113, "Full market values are €96,500,000 for A and €198,000,000 for B; the total is €294,500,000.",
         r"\textcolor{red}{Full market values are €96,500,000 for A and €198,000,000 for B; the total is €294,500,000.}"),
        (113, "and portfolio OAS is", r"and \textcolor{red}{portfolio OAS is}"),
        (140, "one-year return with unchanged spreads", r"one-year return with \textcolor{red}{unchanged spreads}"),
        (140, r"with IG spreads up 50\% and HY spreads doubled",
         r"with \textcolor{red}{IG spreads up 50\% and HY spreads doubled}"),
    )
    for change in changes:
        content = on_page(content, *change)
    content = content.replace(r"\begin{document}", MARKER + "\n" + r"\begin{document}", 1)
    TARGET.write_text(content, encoding="utf-8")


if __name__ == "__main__":
    main()
