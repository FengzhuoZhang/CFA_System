"""Restore emphasis found in the remaining Pathway slide screenshots, pages 12–88.

This pass handles bold table headings/labels, a selected bold formula family,
and the answer emphasis on page 88. Red screenshot bullets are decorative and
are not represented as colored words. Run after the other Pathway style passes.
"""

from pathlib import Path

from style_pathway_screenshots_more import on_page


ROOT = Path(__file__).resolve().parents[3]
TARGET = ROOT / "extracted_files/Pathway-Portfolio Management 笔记.tex"
MARKER = "% Remaining early Pathway screenshot emphasis restored"


def main() -> None:
    content = TARGET.read_text(encoding="utf-8")
    if MARKER in content:
        return
    changes = [
        # p12: black-on-white bold table headings and left-column labels.
        (12, r" & Fundamental & Quantitative\\\hline",
             r" & \textbf{Fundamental} & \textbf{Quantitative}\\\hline"),
        (12, "Style & Subjective", r"\textbf{Style} & Subjective"),
        (12, "Decision-making process &", r"\textbf{Decision-making process} &"),
        (12, "Primary resources &", r"\textbf{Primary resources} &"),
        (12, "Information used &", r"\textbf{Information used} &"),
        (12, "Analysis focus &", r"\textbf{Analysis focus} &"),
        (12, "Orientation to data &", r"\textbf{Orientation to data} &"),
        (12, "Portfolio construction &", r"\textbf{Portfolio construction} &"),
        (12, "Monitor and rebalance &", r"\textbf{Monitor and rebalance} &"),
        # p33–34: source equation images use bold mathematical lettering.
        (33, r"E(R_A)=\mathrm{IC}\sqrt{\mathrm{BR}}\,\sigma_{R_A}\,\mathrm{TC}",
             r"\boldsymbol{E(R_A)=\mathrm{IC}\sqrt{\mathrm{BR}}\,\sigma_{R_A}\,\mathrm{TC}}"),
        (33, r"\text{Active share}=\frac12\sum_{i=1}^{n}|w_{P,i}-w_{B,i}|",
             r"\boldsymbol{\text{\textbf{Active share}}=\frac12\sum_{i=1}^{n}|w_{P,i}-w_{B,i}|}"),
        (34, r"\sigma_{R_A}=\sqrt{\sigma^2_{\sum_k(\beta_{P,k}-\beta_{B,k})F_k}+\sigma^2_{\alpha+\varepsilon}}",
             r"\boldsymbol{\sigma_{R_A}=\sqrt{\sigma^2_{\sum_k(\beta_{P,k}-\beta_{B,k})F_k}+\sigma^2_{\alpha+\varepsilon}}}"),
        (34, r"R_A=\sum_k(\beta_{P,k}-\beta_{B,k})F_k+(\alpha+\varepsilon)",
             r"\boldsymbol{R_A=\sum_k(\beta_{P,k}-\beta_{B,k})F_k+(\alpha+\varepsilon)}"),
        # p43: all source building-block phrases use heavy serif text.
        (43, r"\textbullet\ Emphasizes macro factors", r"\textbullet\ \textbf{Emphasizes macro factors}", 2),
        (43, r"\textbullet\ Factor timing", r"\textbullet\ \textbf{Factor timing}", 2),
        (43, r"\textbullet\ Diversified", r"\textbullet\ \textbf{Diversified}", 4),
        (43, r"\textbullet\ \textbf{Diversified} or concentrated depending on strategy and style",
             r"\textbullet\ \textbf{Diversified or concentrated depending on strategy and style}", 2),
        (43, r"\textbullet\ Emphasizes security specific factors", r"\textbullet\ \textbf{Emphasizes security specific factors}"),
        (43, r"\textbullet\ No factor timing", r"\textbullet\ \textbf{No factor timing}"),
        (43, r"\textbullet\ Emphasizes firm specific characteristics or factors",
             r"\textbullet\ \textbf{Emphasizes firm specific characteristics or factors}"),
        (43, r"\textbullet\ Potential factor timing", r"\textbullet\ \textbf{Potential factor timing}"),
        # p44: framework headings and category labels are bold.
        (44, r" & Absolute Framework & Relative Framework\\\hline",
             r" & \textbf{Absolute Framework} & \textbf{Relative Framework}\\\hline"),
        (44, "Objective Function &", r"\textbf{Objective Function} &"),
        (44, "Constraints:", r"\textbf{Constraints}:", 3),
        # p53: portfolio columns and first-column metric labels are bold.
        (53, r" & Portfolio 1 & Portfolio 2 & Portfolio 3\\\hline",
             r" & \textbf{Portfolio 1} & \textbf{Portfolio 2} & \textbf{Portfolio 3}\\\hline"),
        (53, "Market value &", r"\textbf{Market value} &"),
        (53, "Average time to maturity &", r"\textbf{Average time to maturity} &"),
        (53, "Macaulay duration &", r"\textbf{Macaulay duration} &"),
        (53, "Convexity & 154.11", r"\textbf{Convexity} & 154.11"),
        # p55: both source convexity equations are bold.
        (55, r"\text{Convexity}=\frac{\text{Macaulay duration}^2+\text{Macaulay duration}+\text{Dispersion}}{(1+\text{cash flow yield})^2}",
             r"\boldsymbol{\text{\textbf{Convexity}}=\frac{\text{\textbf{Macaulay duration}}^2+\text{\textbf{Macaulay duration}}+\text{\textbf{Dispersion}}}{(1+\text{\textbf{cash flow yield}})^2}}"),
        (55, r"\text{Convexity}=\frac{\text{Macaulay duration}^2+\text{Macaulay duration}+\text{[cropped at right edge]}}{(1+\text{cash flow yield})^2}",
             r"\boldsymbol{\text{\textbf{Convexity}}=\frac{\text{\textbf{Macaulay duration}}^2+\text{\textbf{Macaulay duration}}+\text{\textbf{[cropped at right edge]}}}{(1+\text{\textbf{cash flow yield}})^2}}"),
        # p64–65: comparison heading and futures-BPV equations use heavy type.
        (64, r"Multiple Liabilities & Single Liability\\\hline",
             r"\textbf{Multiple Liabilities} & \textbf{Single Liability}\\\hline"),
        (65, r"N_f=\frac{\operatorname{BPV}_{L}-\operatorname{BPV}_{A}}{\operatorname{BPV}_{\rm futures}}",
             r"\boldsymbol{N_f=\frac{\operatorname{BPV}_{L}-\operatorname{BPV}_{A}}{\operatorname{BPV}_{\rm futures}}}"),
        (65, r"\operatorname{BPV}_{\rm futures}=\frac{\operatorname{BPV}_{\rm CTD}}{\operatorname{CF}_{\rm CTD}}",
             r"\boldsymbol{\operatorname{BPV}_{\rm futures}=\frac{\operatorname{BPV}_{\rm CTD}}{\operatorname{CF}_{\rm CTD}}}"),
        (66, r"\operatorname{BPV}_{A}+\operatorname{NP}\times\frac{\operatorname{BPV}_{\rm SWAP}}{100}=\operatorname{BPV}_{L}",
             r"\boldsymbol{\operatorname{BPV}_{A}+\operatorname{NP}\times\frac{\operatorname{BPV}_{\rm SWAP}}{100}=\operatorname{BPV}_{L}}"),
        # p88: source italicizes the decision word and bolds the answer.
        (88, "the least attractive portfolio positioning strategy",
             r"the \emph{least} attractive portfolio positioning strategy"),
        (88, r"{\small\noindent • Bis correct.\par}",
             r"{\small\noindent • \textbf{Bis correct.}\par}"),
        (88, "A. Purchasing a 10-year", r"\textcolor{red}{A.} Purchasing a 10-year"),
        (88, "B. Entering a pay-fixed", r"\textcolor{red}{B.} Entering a pay-fixed"),
        (88, "C. Purchasing a 20-year", r"\textcolor{red}{C.} Purchasing a 20-year"),
    ]
    for change in changes:
        content = on_page(content, *change)
    content = content.replace(r"\begin{document}", MARKER + "\n" + r"\begin{document}", 1)
    TARGET.write_text(content, encoding="utf-8")
    print(f"Restored {len(changes)} early screenshot emphasis runs")


if __name__ == "__main__":
    main()
