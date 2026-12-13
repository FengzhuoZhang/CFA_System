"""Restore emphasis from four Pathway equation/explanation screenshots.

The screenshots are p031_i2, p038_i1, p038_i3, and p039_i1. Their text is
already transcribed as editable LaTeX; this pass styles matching phrases
without changing the transcription. Run after the other Pathway style passes.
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
        raise RuntimeError(f"Page {page}: expected one {before[:70]!r}; found {block.count(before)}")
    return content[:match.end()] + block.replace(before, after, 1) + content[end:]


def main() -> None:
    content = TARGET.read_text(encoding="utf-8")
    changes = (
        # p031_i2: red factor-exposure, blue alpha, and green noise boxes.
        (31, r"\(\beta_{P,k}\) is the portfolio's sensitivity to rewarded factor \(k\);",
         r"\textcolor{red}{\(\beta_{P,k}\) is the portfolio's sensitivity to rewarded factor \(k\)};"),
        (31, r"\(\beta_{B,k}\) is the benchmark's sensitivity to that factor; and \(F_k\) is its return.",
         r"\textcolor{red}{\(\beta_{B,k}\) is the benchmark's sensitivity to that factor; and \(F_k\) is its return}."),
        (31, r"The alpha \(\alpha\) is active return attributable to the manager's specific skills or strategies.",
         r"\textcolor{blue}{The alpha \(\alpha\) is active return attributable to the manager's specific skills or strategies}."),
        (31, r"\(\varepsilon\) is idiosyncratic return, also called noise or luck.",
         r"\textcolor{green}{\(\varepsilon\) is idiosyncratic return, also called noise or luck}."),
        (31, "The annotations identify factor exposures as long-term strategic positions, alpha as short-term strategic adjustments, and epsilon as luck.",
         r"The annotations identify \textcolor{red}{factor exposures as long-term strategic positions}, \textcolor{blue}{alpha as short-term strategic adjustments}, and \textcolor{green}{epsilon as luck}."),

        # p038_i1: green and pink boxes around variance contributions.
        (38, r"\(CV_i\) is asset \(i\)'s contribution to it;",
         r"\textcolor{green}{\(CV_i\) is asset \(i\)'s contribution to it};"),
        (38, r"\(C_{ip}\) is covariance between asset \(i\) and the portfolio.",
         r"\textcolor{red}{\(C_{ip}\) is covariance between asset \(i\) and the portfolio}."),
        (38, "The Chinese annotations say this is the portfolio-variance formula from CFA Level I, split into each asset's contribution; dividing that contribution by the asset's weight yields its covariance with the portfolio.",
         r"\textcolor{red}{The Chinese annotations say this is the portfolio-variance formula from CFA Level I, split into each asset's contribution; dividing that contribution by the asset's weight yields its covariance with the portfolio}."),

        # p038_i3: black bold table labels and red handwritten solution notes.
        (38, r"Factor & Coefficient & Variance/covariance with Size & Variance/covariance with Liquidity\\\hline",
         r"\textbf{Factor} & \textbf{Coefficient} & \textbf{Variance/covariance with Size} & \textbf{Variance/covariance with Liquidity}\\\hline"),
        (38, r"Size & 0.793 & 0.00156 & 0.00036\\",
         r"\textbf{Size} & 0.793 & 0.00156 & 0.00036\\"),
        (38, r"Liquidity & -0.274 & 0.00036 & 0.00046\\\hline",
         r"\textbf{Liquidity} & -0.274 & 0.00036 & 0.00046\\\hline"),
        (38, "The annotations write ", r"\textcolor{red}{The annotations write} "),
        (38, "treating the two betas like portfolio weights. Total variance is ",
         r"\textcolor{red}{treating the two betas like portfolio weights. Total variance is} "),
        (38, "Compute each factor's variance contribution using its squared beta times its variance plus the cross-beta covariance term, then divide by total variance: Size contributes 73.3\\% and Liquidity contributes -3.5\\%. Contributions need not sum to 100\\% because the two-factor model does not explain all portfolio risk. A negative contribution indicates that Liquidity reduces total risk.",
         r"\textcolor{red}{Compute each factor's variance contribution using its squared beta times its variance plus the cross-beta covariance term, then divide by total variance: Size contributes 73.3\% and Liquidity contributes -3.5\%. Contributions need not sum to 100\% because the two-factor model does not explain all portfolio risk. A negative contribution indicates that Liquidity reduces total risk}."),

        # p039_i1: red notes and boxed/underlined active-risk phrases.
        (39, "is the variance of portfolio active return;",
         r"is the variance of \textcolor{red}{portfolio active return};"),
        (39, r"\(RC_{ij}\) is covariance of relative returns of assets \(i\) and \(j\);",
         r"\(RC_{ij}\) is covariance of \textcolor{red}{relative returns} of assets \(i\) and \(j\);"),
        (39, r"\(RC_{ip}\) is covariance of relative returns of asset \(i\) and the portfolio.",
         r"\(RC_{ip}\) is covariance of \textcolor{red}{relative returns} of asset \(i\) and the portfolio."),
        (39, "The annotations replace absolute weights with active weights and absolute-return covariances with relative-return covariances.",
         r"\textcolor{red}{The annotations replace absolute weights with active weights and absolute-return covariances with relative-return covariances}."),
    )
    for page, before, after in changes:
        content = change_on_page(content, page, before, after)
    TARGET.write_text(content, encoding="utf-8")


if __name__ == "__main__":
    main()
