"""Restore source-image emphasis in the Core 3 bond attribution example.

The page 8 example was transcribed from img-012.png into five editable tables.
This pass styles the corresponding labels, cells, and explanatory sentences.
Run after style_core34.py. Repeated runs make no further changes.
"""

from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[3]
TARGET = ROOT / "extracted_files/Core 3 Performance Measurement 笔记.tex"
START = r"\paragraph*{Bond attribution example}"
START_STYLED = r"\paragraph*{\textcolor{orange}{Bond attribution example}}"
END = r"\clearpage"


def replace_one(block: str, before: str, after: str) -> str:
    if after in block:
        return block
    count = block.count(before)
    if count != 1:
        raise RuntimeError(f"Expected one bond-table target {before[:70]!r}; found {count}")
    return block.replace(before, after, 1)


def main() -> None:
    content = TARGET.read_text(encoding="utf-8")
    start = content.find(START)
    if start < 0:
        start = content.find(START_STYLED)
    if start < 0:
        raise RuntimeError("Bond attribution example missing")
    end = content.find(END, start)
    if end < 0:
        raise RuntimeError("Bond attribution example page end missing")
    block = content[start:end]
    changes = (
        (START, r"\paragraph*{\textcolor{orange}{Bond attribution example}}"),
        ("The portfolio overweighted long maturity bonds and underweighted short and intermediate maturities, expecting interest rates to fall.",
         r"\textcolor{green}{The portfolio overweighted long maturity bonds and underweighted short and intermediate maturities, expecting interest rates to fall.}"),
        ("It also overweighted corporate bonds and underweighted government bonds, expecting credit spreads to narrow.",
         r"\textcolor{red}{It also overweighted corporate bonds and underweighted government bonds, expecting credit spreads to narrow.}"),
        ("Bond prices fell as market interest rates rose; corporate bonds lost more than government bonds as credit spreads widened. Both expectations were wrong.",
         r"\textcolor{orange}{Bond prices fell as market interest rates rose; corporate bonds lost more than government bonds as credit spreads widened. Both expectations were wrong.}"),
        (r"\multicolumn{6}{c}{Portfolio weights (\%)}\\" + "\n"
         + r"& & Short & Mid & Long & Total\\\hline",
         r"\multicolumn{6}{c}{\textcolor{red}{\textbf{Portfolio weights (\%)}}}\\" + "\n"
         + r"& & \textcolor{blue}{\textbf{Short}} & \textcolor{blue}{\textbf{Mid}} & \textcolor{blue}{\textbf{Long}} & \textbf{Total}\\\hline"),
        (r"\multicolumn{6}{c}{Benchmark weights (\%)}\\",
         r"\multicolumn{6}{c}{\textcolor{red}{\textbf{Benchmark weights (\%)}}}\\"),
        (r"& Government & 10 & 10 & 20 & 40\\",
         r"& \textcolor{blue}{Government} & 10 & 10 & 20 & \textcolor{red}{40}\\"),
        (r"& Corporate & 10 & 20 & 30 & 60\\",
         r"& \textcolor{blue}{Corporate} & 10 & 20 & 30 & \textcolor{red}{60}\\"),
        (r"& Total & 20 & 30 & 50 & 100\\",
         r"& \textbf{Total} & \textcolor{green}{20} & \textcolor{green}{30} & \textcolor{green}{50} & \textbf{100}\\"),
        (r"& Government & 20 & 20 & 15 & 55\\",
         r"& \textcolor{blue}{Government} & 20 & 20 & 15 & \textcolor{red}{55}\\"),
        (r"& Corporate & 15 & 15 & 15 & 45\\",
         r"& \textcolor{blue}{Corporate} & 15 & 15 & 15 & \textcolor{red}{45}\\"),
        (r"& Total & 35 & 35 & 30 & 100",
         r"& \textbf{Total} & \textcolor{green}{35} & \textcolor{green}{35} & \textcolor{green}{30} & \textbf{100}"),
        (r"Portfolio & Total & 4.41 & 7.43 & 10.12 & 8.17\\",
         r"Portfolio & \textbf{Total} & 4.41 & 7.43 & 10.12 & \textcolor{green}{\textbf{8.17}}\\"),
        (r"Benchmark & Total & 4.41 & 7.43 & 10.12 & 7.22",
         r"Benchmark & \textbf{Total} & 4.41 & 7.43 & 10.12 & \textcolor{green}{\textbf{7.22}}"),
        (r"\multicolumn{6}{c}{Return: portfolio / benchmark (\%)}\\",
         r"\multicolumn{6}{c}{\colorbox{orange!20}{\textbf{Return: portfolio / benchmark (\%)}}}\\"),
        (r"Portfolio & Corporate & -4.33 & -6.14 & -5.42 & -5.48\\",
         r"Portfolio & Corporate & -4.33 & -6.14 & \textcolor{red}{-5.42} & -5.48\\"),
        (r"Benchmark & Corporate & -4.33 & -6.14 & -5.86 & -5.44\\",
         r"Benchmark & Corporate & -4.33 & -6.14 & \textcolor{red}{-5.86} & -5.44\\"),
        (r"Portfolio & Total & -3.91 & -5.81 & -5.00 & -5.03\\",
         r"Portfolio & \textbf{Total} & -3.91 & -5.81 & -5.00 & \colorbox{orange!20}{\textbf{-5.03}}\\"),
        (r"Benchmark & Total & -3.84 & -5.58 & -5.12 & -4.83",
         r"Benchmark & \textbf{Total} & -3.84 & -5.58 & -5.12 & \colorbox{orange!20}{\textbf{-4.83}}"),
        (r"Portfolio & Total & -0.78 & -1.74 & -2.50 & -5.03\\",
         r"Portfolio & \textbf{Total} & -0.78 & -1.74 & -2.50 & \colorbox{orange!20}{\textbf{-5.03}}\\"),
        (r"Benchmark & Total & -1.35 & -1.95 & -1.54 & -4.83",
         r"Benchmark & \textbf{Total} & -1.35 & -1.95 & -1.54 & \colorbox{orange!20}{\textbf{-4.83}}"),
        (r"The active return was \(-5.03\%-(-4.83\%)=-0.20\%\).",
         r"\textcolor{orange}{The active return was \(-5.03\%-(-4.83\%)=-0.20\%\).}"),
    )
    for before, after in changes:
        block = replace_one(block, before, after)
    TARGET.write_text(content[:start] + block + content[end:], encoding="utf-8")


if __name__ == "__main__":
    main()
