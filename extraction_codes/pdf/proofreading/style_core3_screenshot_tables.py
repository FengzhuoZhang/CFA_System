"""Restore styles in seven Core 3 text-bearing screenshot transcriptions.

Run after ``style_core34.py`` and the table/line proofreading passes.  This
postprocessor is idempotent and can be tested on a copy by supplying its path.
The reviewed source PNG indices are 011 and 014--019 (source image numbers
12, 15--20).  Source image 13 is handled separately.
"""

from __future__ import annotations

import argparse
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
DEFAULT_TEX = ROOT / "extracted_files" / "Core 3 Performance Measurement 笔记.tex"
MARKER = "% Core 3 screenshot table emphasis restored (images 12, 15-20)"
IDS = (12, 15, 16, 17, 18, 19, 20)


def image_block(content: str, number: int) -> tuple[int, int, str]:
    marker = rf"\paragraph*{{Text from source image {number} ("
    start = content.find(marker)
    if start < 0:
        raise RuntimeError(f"Core 3 image {number}: heading missing")
    following = [place for token in (r"\paragraph*{Text from source image ",
                                     r"\clearpage", r"\subsection*{Source page")
                 if (place := content.find(token, start + len(marker))) >= 0]
    stop = min(following) if following else len(content)
    return start, stop, content[start:stop]


def checked(block: str, old: str, new: str, number: int, count: int = 1) -> str:
    found = block.count(old)
    if found != count:
        raise RuntimeError(f"Core 3 image {number}: {old!r} found {found}, expected {count}")
    return block.replace(old, new)


def add_example(block: str, number: int) -> str:
    first, sep, rest = block.partition("\n")
    if not sep:
        raise RuntimeError(f"Core 3 image {number}: missing opening line")
    return first + "\n" + r"\noindent\textcolor{orange}{\textbf{Example}}\par" + "\n" + rest


def style_image16(block: str) -> str:
    replacements = (
        ("Bottom up & Position marginal contribution to tracking risk & Position marginal contribution to total risk",
         r"Bottom up & \textcolor{red}{Position} marginal contribution to \textcolor{red}{tracking risk} & \textcolor{red}{Position} marginal contribution to \textcolor{red}{total risk}"),
        ("Top down & Attribute tracking risk to relative allocation and selection decisions & Factor marginal contribution to total and specific risk",
         r"Top down & Attribute \textcolor{red}{tracking risk} to \textcolor{red}{relative allocation and selection decisions} & \textcolor{red}{Factor} marginal contribution to \textcolor{red}{total risk} and specific risk"),
        ("Factor based & Factor marginal contribution to tracking risk and active specific risk & Factor marginal contribution to total and specific risk",
         r"Factor based & \textcolor{red}{Factor} marginal contribution to \textcolor{red}{tracking risk} and active specific risk & \textcolor{red}{Factor} marginal contribution to \textcolor{red}{total risk} and specific risk"),
    )
    for old, new in replacements:
        block = checked(block, old, new, 16)
    return block


MANAGER_ROWS = (
    "Value portfolio manager",
    "Small-cap value equities",
    "Large-cap value equities",
    "Growth portfolio manager",
    "Large-cap growth equities",
    "Total",
)


def style_manager_row(block: str, number: int, label: str, shade: bool) -> str:
    lines = block.splitlines(keepends=True)
    matches = [i for i, line in enumerate(lines) if line.startswith(label + " & ")]
    if len(matches) != 1:
        raise RuntimeError(f"Core 3 image {number}: manager row {label!r} not unique")
    i = matches[0]
    body, end = lines[i].split(r"\tabularnewline", 1)
    cells = body.split(" & ")
    if len(cells) != 5:
        raise RuntimeError(f"Core 3 image {number}: five table cells expected")
    kind = "emph" if label in MANAGER_ROWS[1:3] + MANAGER_ROWS[4:5] else "textbf"
    cells = [(r"\cellcolor{green!18}" if shade else "") + rf"\{kind}{{{cell}}}" for cell in cells]
    lines[i] = " & ".join(cells) + r"\tabularnewline" + end
    return "".join(lines)


def style_manager_table(block: str, number: int) -> str:
    for label in MANAGER_ROWS:
        shaded = (number in (18, 19) and label in ("Value portfolio manager", "Growth portfolio manager")) or (
            number == 20 and label in ("Small-cap value equities", "Large-cap value equities", "Large-cap growth equities"))
        block = style_manager_row(block, number, label, shaded)
    return block


def process(content: str) -> str:
    if MARKER in content:
        return content
    if r"\usepackage[table]{xcolor}" not in content:
        if r"\usepackage{xcolor}" in content:
            content = content.replace(r"\usepackage{xcolor}", r"\usepackage[table]{xcolor}", 1)
        else:
            needle = r"\usepackage{amsmath,amssymb,graphicx,geometry,longtable,array}"
            if needle not in content:
                raise RuntimeError("Core 3 preamble changed")
            content = content.replace(needle, needle + "\n" + r"\usepackage[table]{xcolor}", 1)
    for number in IDS:
        start, stop, block = image_block(content, number)
        if number in (12, 15, 17, 18, 19, 20):
            block = add_example(block, number)
        if number == 12:
            for phrase in ("Factor tilts return", "Security selection", "Active return"):
                block = checked(block, phrase + " &", r"\textbf{" + phrase + "} &", number)
        elif number == 15:
            block = checked(block, "Total & 0.11", r"\textbf{Total} & 0.11", number)
        elif number == 16:
            block = style_image16(block)
        else:
            if number == 17:
                block = checked(block, "The fund sponsor hires value and growth portfolio managers.",
                                r"The fund sponsor \textcolor{red}{hires two managers} to manage the fund: Value Portfolio Manager and Growth Portfolio Manager.", number)
            elif number in (18, 19):
                block = checked(block, "(macro decision)", r"(\textcolor{red}{macro} decision)", number)
            else:
                block = checked(block, "(micro decision)", r"(\textcolor{red}{micro} decision)", number)
            block = style_manager_table(block, number)
        content = content[:start] + block + content[stop:]
    preamble, separator, body = content.partition(r"\begin{document}")
    if not separator:
        raise RuntimeError("Core 3 document marker missing")
    return preamble + MARKER + "\n" + separator + body


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, default=DEFAULT_TEX)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    output = args.output or args.input
    before = args.input.read_text(encoding="utf-8")
    after = process(before)
    output.write_text(after, encoding="utf-8")
    print(f"Core 3 screenshots: {'already styled' if before == after else 'styled images 12, 15-20'} -> {output}")


if __name__ == "__main__":
    main()
