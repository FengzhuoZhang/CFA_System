"""Restore emphasis from seven early Pathway text screenshots.

These source images are p001_i1, p015_i1, p027_i1, p029_i1/i2, and
p030_i1/i2. Their content was transcribed as editable LaTeX. Run after
style_pathway.py and style_pathway_screenshots.py. This pass is idempotent.
"""

from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[3]
TARGET = ROOT / "extracted_files/Pathway-Portfolio Management 笔记.tex"
PAGE = re.compile(r"\\section\*\{Original page (\d+)\}\n")


def change_on_page(content: str, page: int, before: str, after: str) -> str:
    markers = list(PAGE.finditer(content))
    match = next((m for m in markers if int(m.group(1)) == page), None)
    if match is None:
        raise RuntimeError(f"Page {page} marker missing")
    index = markers.index(match)
    end = markers[index + 1].start() if index + 1 < len(markers) else len(content)
    block = content[match.end():end]
    if after in block:
        return content
    if block.count(before) != 1:
        raise RuntimeError(f"Page {page}: expected one {before[:60]!r}; found {block.count(before)}")
    return content[:match.end()] + block.replace(before, after, 1) + content[end:]


def main() -> None:
    content = TARGET.read_text(encoding="utf-8")
    changes = (
        # p001_i1: factor table, red terms and bold row labels.
        (1, r"Factor & Description\\\hline", r"\textbf{Factor} & \textbf{Description}\\\hline"),
        (1, "Growth & Growth stocks are generally associated with high-performing companies with an above-average net income growth rate and high P/Es.",
         r"\textbf{Growth} & Growth stocks are generally associated with high-performing companies with an \textcolor{red}{above-average} net income growth rate and \textcolor{red}{high} P/Es."),
        (1, "Value (HML) & Value stocks are generally associated with mature companies that have stable net incomes or are experiencing a cyclical downturn. Value stocks frequently have low price-to-book and price-to-earnings ratios as well as high dividend yields.",
         r"\textbf{Value} (\textcolor{red}{HML}) & Value stocks are generally associated with mature companies that have \textcolor{red}{stable} net incomes or are experiencing a \textcolor{red}{cyclical} downturn. Value stocks frequently have \textcolor{red}{low} price-to-book and price-to-earnings ratios as well as \textcolor{red}{high} dividend yields."),
        (1, "Size (SMB) & A tilt toward smaller size involves buying stocks with low float-adjusted market capitalization.",
         r"\textbf{Size} (\textcolor{red}{SMB}) & A tilt toward smaller size involves buying stocks with \textcolor{red}{low} float-adjusted market capitalization."),
        (1, "Yield & Yield is identified as dividend yield relative to other stocks. High dividend-yielding stocks may provide excess returns in low interest rate environments.",
         r"\textbf{Yield} & Yield is identified as dividend yield relative to other stocks. \textcolor{red}{High dividend-yielding stocks may provide excess returns in low interest rate environments}."),
        (1, "Momentum (WML) & Momentum attempts to capture further returns from stocks that have experienced an above-average increase in price during the prior period.",
         r"\textbf{Momentum} (\textcolor{red}{WML}) & Momentum attempts to capture further returns from stocks that have experienced an above-average increase in price during the prior period."),
        (1, "Quality & Quality stocks might include those with consistent earnings and dividend growth, high cash flow to earnings, and low debt-to-equity ratios.",
         r"\textbf{Quality} & Quality stocks might include those with \textcolor{red}{consistent} earnings and dividend growth, \textcolor{red}{high} cash flow to earnings, and \textcolor{red}{low} debt-to-equity ratios."),
        (1, "Volatility & Low volatility is desired by investors seeking to lower their downside risk. Volatility is often measured as the standard deviation of stock returns.",
         r"\textbf{Volatility} & Low volatility is desired by investors seeking to lower their downside risk. Volatility is often measured as the standard deviation of stock returns."),
        (1, "Yield: 指 dividend yield (D/P). Quality: 指盈利质量.",
         r"Yield: \textcolor{red}{指 dividend yield (D/P)}. Quality: \textcolor{red}{指盈利质量}."),

        # p015_i1: example table and handwritten red answers.
        (15, r"Company & Price & 12-month forward EPS & 3-year EPS growth forecast & Dividend yield & Industry sector & Sector average P/E\\\hline",
         r"\textbf{Company} & \textbf{Price} & \textbf{12-month forward EPS} & \textbf{3-year EPS growth forecast} & \textbf{Dividend yield} & \textbf{Industry sector} & \textbf{Sector average P/E}\\\hline"),
        (15, "Handwritten P/E calculations: A = 10; B = 28; C = 2.2; D = 16.",
         r"Handwritten \textcolor{red}{P/E} calculations: A = \textcolor{red}{10}; B = \textcolor{red}{28}; C = \textcolor{red}{2.2}; D = \textcolor{red}{16}."),
        (15, "Relative approach: B公司P/E为28，低于行业平均，可以利用相对价值法购入；C公司P/E虽然也低，但是EPS增速为负，才是低市盈率的原因。",
         r"Relative approach: \textcolor{red}{B公司P/E为28，低于行业平均，可以利用相对价值法购入；C公司P/E虽然也低，但是EPS增速为负，才是低市盈率的原因。}"),
        (15, "Income investing: D公司的Dividend yield最高，符合income investing。",
         r"Income investing: \textcolor{red}{D公司的Dividend yield最高，符合income investing。}"),
        (15, "GARP: 看中高增长，且当前的价格是合理的，符合条件的是A公司。",
         r"GARP: \textcolor{red}{看中高增长，且当前的价格是合理的，符合条件的是A公司。}"),
        (15, "Deep-value approach: 还剩下C公司。",
         r"Deep-value approach: \textcolor{red}{还剩下C公司。}"),

        # p027_i1: red outlines emphasize the numeric columns and IC results.
        (27, r"Stock & Factor score & Subsequent month return (\%) & Rank of factor score & Rank of return\\\hline",
         r"\textbf{Stock} & \textbf{Factor score} & \textbf{Subsequent month return (\%)} & \textbf{Rank of factor score} & \textbf{Rank of return}\\\hline"),
        (27, "Pearson IC: -0.80\\%. Spearman rank IC: 40.00\\%.",
         r"\textcolor{red}{Pearson IC: -0.80\%}. \textcolor{red}{Spearman rank IC: 40.00\%}."),

        # p029_i1: highlighted terms in the style-score explanation.
        (29, r"\textbf{A. Large-cap, mid-cap, and small-cap classifications.}",
         r"\textbf{\textcolor{red}{A.} Large-cap, mid-cap, and small-cap classifications.}"),
        (29, r"\textbf{B. Measuring growth, value, and core characteristics.}",
         r"\textbf{\textcolor{red}{B.} Measuring growth, value, and core characteristics.}"),
        (29, "Analysis starts with assigning a style score to each individual stock. The difference between the stock's growth and value scores is called the net style score.",
         r"Analysis starts with \textcolor{red}{assigning a style score} to each individual stock. The \textcolor{red}{difference} between the \textcolor{red}{stock's growth and value scores is called the net style score}."),
        (29, r"Value Score Components and Weights & & Growth Score Components and Weights & \\\hline",
         r"\textbf{Value Score Components and Weights} & & \textbf{Growth Score Components and Weights} & \\\hline"),
        (29, r"Forward-looking measures & 50.0\% & Forward-looking measures & 50.0\%\\",
         r"\textbf{Forward-looking measures} & \textbf{50.0\%} & \textbf{Forward-looking measures} & \textbf{50.0\%}\\"),
        (29, r"Historical measures & 50.0\% & Historical measures & 50.0\%\\",
         r"\textbf{Historical measures} & \textbf{50.0\%} & \textbf{Historical measures} & \textbf{50.0\%}\\"),

        # p029_i2: bold column labels and red boxed/underlined phrases.
        (29, r"The value style & The growth style\\\hline",
         r"\textbf{The value style} & \textbf{The growth style}\\\hline"),
        (29, "Z-scores for each variable are calculated and aggregated for each security to determine the security's overall style characteristics.",
         r"\textcolor{red}{Z-scores} for each variable are calculated and aggregated for each security to determine the security's overall style characteristics."),
        (29, "so-called ``value inclusion factor'' of 0.6, which means that the stock could have both value and growth characteristics and contributes to the performance of the value and growth indexes by 60\\% and 40\\%, respectively.",
         r"so-called \textcolor{red}{``value inclusion factor'' of 0.6}, which means that the stock could have \textcolor{red}{both value and growth characteristics and contributes to the performance of the value and growth indexes by 60\% and 40\%, respectively}."),

        # p030_i1: the underlined RBSA expression and constrained weights.
        (30, r"\qquad R_p=a+b_1\mathrm{SCG}+b_2\mathrm{LCG}+b_3\mathrm{SCV}+b_4\mathrm{LCV}+\varepsilon.",
         r"\qquad \textcolor{red}{\underline{R_p=a+b_1\mathrm{SCG}+b_2\mathrm{LCG}+b_3\mathrm{SCV}+b_4\mathrm{LCV}+\varepsilon}}."),
        (30, r"with \(\sum_{s=1}^{m}\beta^s=1\) and \(\beta^s>0\) for a long-only portfolio.",
         r"with \textcolor{red}{\(\sum_{s=1}^{m}\beta^s=1\) and \(\beta^s>0\) for a long-only portfolio}."),

        # p030_i2: bold table labels, red underlined benefits/drawbacks.
        (30, r" & HBSA & RBSA\\\hline", r" & \textbf{HBSA} & \textbf{RBSA}\\\hline"),
        (30, "Benefits & More accurate because it uses actual portfolio holdings; assesses each individual holding's contribution to style. & No requirement on holding details; simple and easy to apply.",
         r"\textbf{Benefits} & \textcolor{red}{More accurate} because it uses actual portfolio holdings; \textcolor{red}{assesses each individual holding's contribution to style}. & \textcolor{red}{No requirement on holding details}; \textcolor{red}{simple and easy to apply}."),
        (30, "Drawbacks & Requires all holding positions and style attributes of each [source line is cropped]; limited derivatives data reduce efficiency when derivatives are used; different systems use different definitions of style. & Data flaws in the application design reduce accuracy; output constraints can limit detection of extreme styles.",
         r"\textbf{Drawbacks} & \textcolor{red}{Requires all holding positions} and style attributes of each [source line is cropped]; limited derivatives data \textcolor{red}{reduce efficiency when derivatives are used}; different systems use different definitions of style. & Data \textcolor{red}{flaws} in the application design \textcolor{red}{reduce accuracy}; output \textcolor{red}{constraints can limit detection of extreme styles}."),
    )
    for page, before, after in changes:
        content = change_on_page(content, page, before, after)

    # The red outline encloses all four numeric columns of the Pearson/Spearman
    # example. Color each row's values without changing the numbers.
    for label, score, return_value, factor_rank, return_rank in (
        ("A", "-1.45", "-3.00", "9", "8"),
        ("B", "-1.16", "-0.60", "8", "7"),
        ("C", "-0.60", "-0.50", "7", "6"),
        ("D", "-0.40", "-0.48", "6", "5"),
        ("E", "0.00", "1.20", "5", "4"),
        ("F", "0.40", "3.00", "4", "3"),
        ("G", "0.60", "3.02", "3", "2"),
        ("H", "1.16", "3.05", "2", "1"),
        ("I", "1.45", "-8.50", "1", "9"),
    ):
        before = f"{label} & {score} & {return_value}\\% & {factor_rank} & {return_rank}\\\\"
        after = (f"{label} & \\textcolor{{red}}{{{score}}} & "
                 f"\\textcolor{{red}}{{{return_value}\\%}} & "
                 f"\\textcolor{{red}}{{{factor_rank}}} & "
                 f"\\textcolor{{red}}{{{return_rank}}}\\\\")
        content = change_on_page(content, 27, before, after)
    TARGET.write_text(content, encoding="utf-8")


if __name__ == "__main__":
    main()
