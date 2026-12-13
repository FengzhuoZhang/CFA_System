"""Restore emphasis in three Pathway text screenshots with dense highlights.

The source images are p38 image 2, p137 image 3, and p156 image 1. The saved
OCR transcription stays as editable LaTeX. This script is idempotent and runs
after the other Pathway proofreading and native-text styling steps.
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
        raise RuntimeError(f"Page {page}: expected one text target; found {block.count(before)}")
    updated = block.replace(before, after, 1)
    return content[:match.end()] + updated + content[end:]


def main() -> None:
    content = TARGET.read_text(encoding="utf-8")
    if r"\usepackage{xcolor}" not in content:
        anchor = r"\usepackage{amsmath,amssymb,graphicx}"
        if anchor not in content:
            raise RuntimeError("Pathway preamble changed; add xcolor manually")
        content = content.replace(anchor, anchor + "\n" + r"\usepackage{xcolor}", 1)

    changes = (
        (38,
         r" & Portfolio weight & Standard deviation & Corr. A & Corr. B & Corr. C & Variance contribution & Percent of variance\\\hline",
         r" & \textbf{Portfolio weight} & \textbf{Standard deviation} & \textbf{Corr. A} & \textbf{Corr. B} & \textbf{Corr. C} & \textbf{Variance contribution} & \textbf{Percent of variance}\\\hline"),
        (38,
         r"Portfolio & 100\% & 11.92\% & 0.88 & 0.78 & 0.20 & 0.014212 & 100\%\\\hline",
         r"Portfolio & \textbf{100\%} & \textcolor{red}{\textbf{11.92\%}} & \colorbox{yellow!50}{\textbf{0.88}} & \colorbox{yellow!50}{\textbf{0.78}} & \colorbox{yellow!50}{\textbf{0.20}} & \textcolor{red}{\textbf{0.014212}} & \textbf{100\%}\\\hline"),
        (38,
         "This is unsurprising because its correlation with the portfolio is 0.88.",
         r"\textcolor{red}{This is unsurprising because its correlation with the portfolio is 0.88.}"),
        (137,
         r"Tenor & Coupon & Bond yield & Benchmark yield & Yield spread\\\hline",
         r"\textbf{Tenor} & \textbf{Coupon} & \textbf{Bond yield} & \textbf{Benchmark yield} & \textbf{Yield spread}\\\hline"),
        (137,
         r"10 years & 1.35\% & 1.25\% & 0.75\% & 0.50\%\\",
         r"10 years & 1.35\% & \colorbox{yellow!50}{1.25\%} & \colorbox{yellow!50}{0.75\%} & \colorbox{yellow!50}{0.50\%}\\"),
        (137,
         r"15 years & 2.00\% & 1.95\% & 1.10\% & 0.85\%\\",
         r"15 years & 2.00\% & \colorbox{yellow!50}{1.95\%} & \colorbox{yellow!50}{1.10\%} & \colorbox{yellow!50}{0.85\%}\\"),
        (137,
         r"9.5 years & 1.35\% & 1.225\% & 0.725\% & 0.50\%\\",
         r"9.5 years & 1.35\% & \textcolor{red}{1.225\%} & \textcolor{red}{0.725\%} & \textcolor{blue}{0.50\%}\\"),
        (137,
         r"14.5 years & 2.00\% & 1.88\% & 1.065\% & 0.815\%\\\hline",
         r"14.5 years & 2.00\% & \textcolor{red}{1.88\%} & \textcolor{red}{1.065\%} & \textcolor{blue}{0.815\%}\\\hline"),
        (137,
         "because its spread curve is flat at 0.50\\%.",
         r"because its spread curve is \colorbox{yellow!50}{flat at 0.50\%}."),
        (137,
         "The 0.07\\% YTM decline is attributed equally to benchmark yield and credit spread",
         r"The \colorbox{yellow!50}{0.07\% YTM decline} is attributed equally to \textcolor{red}{benchmark yield} and \textcolor{blue}{credit spread}"),
        (137,
         "Incremental price-appreciation income",
         r"\textcolor{red}{Incremental price-appreciation income}"),
        (156,
         r"Benchmark & Typical manager or use\\\hline",
         r"\textbf{Benchmark} & \textbf{Typical manager or use}\\\hline"),
        (156,
         "Decision price & Quantitative portfolio managers",
         r"Decision price & \textcolor{red}{Quantitative} portfolio managers"),
        (156,
         "Previous close & Quantitative portfolio managers",
         r"Previous close & \textcolor{red}{Quantitative} portfolio managers"),
        (156,
         "Opening price & Fundamental managers seeking to minimize trading cost",
         r"Opening price & \textcolor{red}{Fundamental} managers seeking to minimize trading cost"),
        (156,
         "Arrival price & Managers seeking short-term alpha or lower trading cost",
         r"Arrival price & Managers \textcolor{red}{seeking short-term alpha} or lower trading cost"),
        (156,
         "VWAP & Passive funds that want to participate with volume patterns",
         r"VWAP & \textcolor{red}{Passive funds} that want to \colorbox{yellow!50}{participate with volume patterns}"),
        (156,
         "TWAP & Passive funds that want to exclude potential trade outliers (unable to participate in those outliers)",
         r"TWAP & \textcolor{red}{Passive funds} that want to \textcolor{red}{exclude potential trade outliers} \colorbox{yellow!50}{(unable to participate in those outliers)}"),
        (156,
         "Closing price & Funds valued at the day's close, seeking to minimize tracking error",
         r"Closing price & \textcolor{red}{Funds valued at the day's close}, \textcolor{red}{seeking to minimize tracking error}"),
        (156,
         "Price target & Managers seeking short-term alpha",
         r"Price target & Managers \textcolor{red}{seeking short-term alpha}"),
    )
    for page, before, after in changes:
        content = change_on_page(content, page, before, after)
    TARGET.write_text(content, encoding="utf-8")


if __name__ == "__main__":
    main()
