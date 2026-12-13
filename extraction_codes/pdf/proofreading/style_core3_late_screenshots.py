"""Restore emphasis from six later Core 3 text screenshots.

The screenshots are img-021, img-032, img-033, and img-042–044. Their
proofread content is editable LaTeX. This scoped pass styles corresponding
words and table cells without changing the transcription, and is idempotent.
Run after style_core34.py.
"""

from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[3]
TARGET = ROOT / "extracted_files/Core 3 Performance Measurement 笔记.tex"
CAPTION = re.compile(r"\\paragraph\*\{Text from source image (\d+) \(page \d+\)\}")


def in_image(content: str, image: int, before: str, after: str) -> str:
    captions = list(CAPTION.finditer(content))
    match = next((m for m in captions if int(m.group(1)) == image), None)
    if match is None:
        raise RuntimeError(f"Source image {image} caption missing")
    index = captions.index(match)
    next_caption = captions[index + 1].start() if index + 1 < len(captions) else len(content)
    next_page = content.find(r"\subsection*{Source page ", match.end())
    end = min(next_caption, next_page if next_page >= 0 else len(content))
    block = content[match.end():end]
    if after in block:
        return content
    count = block.count(before)
    if count != 1:
        raise RuntimeError(f"Image {image}: expected one {before[:70]!r}; found {count}")
    return content[:match.end()] + block.replace(before, after, 1) + content[end:]


def main() -> None:
    content = TARGET.read_text(encoding="utf-8")
    changes = (
        # img-021: the orange summary title and red decision criteria.
        (22, r"\textbf{Attribution-method comparison}\par",
         r"\textcolor{orange}{\textbf{Attribution-method comparison}}\par"),
        (22, "Advantage & Easiest &  & Most accurate",
         r"Advantage & \textbf{Easiest} &  & \textbf{Most accurate}"),
        (22, "Disadvantage & Least accurate & Ignores timing or trading effect & Time-consuming",
         r"Disadvantage & \textbf{Least accurate} & \textbf{Ignores timing or trading effect} & \textbf{Time-consuming}"),
        (22, "Suitable for & No holding data; marketing & Passive investment & Active investment",
         r"Suitable for & \textbf{No holding data; marketing} & \textbf{Passive investment} & \textbf{Active investment}"),
        (22, "The choice depends on data availability and quality, client reporting requirements, and investment-decision complexity.",
         r"The choice depends on \textcolor{red}{data availability and quality}, \textcolor{red}{client reporting requirements}, and \textcolor{red}{investment-decision complexity}."),

        # img-032: orange Example badge and bold drawdown event labels.
        (33, r"\textbf{Monthly returns and drawdown}\par",
         r"\textcolor{orange}{\textbf{Monthly returns and drawdown}}\par"),
        (33, "& Drawdown begins\\tabularnewline", r"& \textbf{Drawdown begins}\tabularnewline"),
        (33, "& Maximum drawdown\\tabularnewline", r"& \textbf{Maximum drawdown}\tabularnewline"),
        (33, "& Recovery begins\\tabularnewline", r"& \textbf{Recovery begins}\tabularnewline"),
        (33, "& Recovered\\tabularnewline", r"& \textbf{Recovered}\tabularnewline"),

        # img-033: colored fee labels and source handwritten notes.
        (34, r"\textbf{Sample fee structure}\par",
         r"\colorbox{black!10}{\textbf{Sample fee structure}}\par"),
        (34, r"Standard fee & 0.50\%",
         r"\textcolor{blue}{\textbf{Standard fee}} & 0.50\%"),
        (34, r"Base fee & 0.25\%",
         r"\textcolor{red}{\textbf{Base fee}} & 0.25\%"),
        (34, r"Sharing on active return beyond base fee & 20\%",
         r"\textcolor{red}{\textbf{Sharing on active return beyond base fee}} & 20\%"),
        (34, r"Breakeven active return & 1.50\%",
         r"\textcolor{green}{\textbf{Breakeven active return}} & 1.50\%"),
        (34, r"Maximum annual fee & 0.75\%",
         r"\textcolor{red}{\textbf{Maximum annual fee}} & 0.75\%"),
        (34, "标准费是另一种固定收费结构；底费为固定保底收费；分成费按超出底费的主动回报计算；最高年费封顶为 0.75\\%。",
         r"\textcolor{blue}{标准费是另一种固定收费结构}；\textcolor{red}{底费为固定保底收费}；\textcolor{red}{分成费按超出底费的主动回报计算}；\textcolor{red}{最高年费封顶为 0.75\%}。"),
        (34, r"\textbf{Numerical examples for annual periods}\par",
         r"\colorbox{black!10}{\textbf{Numerical examples for annual periods}}\par"),

        # img-042: green outlines around the opening assets and share rows.
        (43, "Beginning assets (31 Aug) &  & 100 & 98.3 & 116.83 & 137.69 & 452.82",
         r"\textcolor{green}{Beginning assets (31 Aug)} &  & \textcolor{green}{100} & \textcolor{green}{98.3} & \textcolor{green}{116.83} & \textcolor{green}{137.69} & \textcolor{green}{452.82}"),
        (43, "10 Sep & 0.67 & 12",
         r"10 Sep & \colorbox{green!20}{\textbf{0.67}} & 12"),
        (43, r"Share of total beginning assets &  & 22.08\% & 21.71\% & 25.80\% & 30.41\% & 100.00\%",
         r"\textcolor{green}{Share of total beginning assets} &  & \textcolor{green}{22.08\%} & \textcolor{green}{21.71\%} & \textcolor{green}{25.80\%} & \textcolor{green}{30.41\%} & \textcolor{green}{100.00\%}"),

        # img-043: red box around each weighted composite-return input.
        (44, r"A & 22.08\% & 8.67\%",
         r"A & \textcolor{red}{22.08\%} & \textcolor{red}{8.67\%}"),
        (44, r"B & 21.71\% & 2.82\%",
         r"B & \textcolor{red}{21.71\%} & \textcolor{red}{2.82\%}"),
        (44, r"C & 25.80\% & 2.41\%",
         r"C & \textcolor{red}{25.80\%} & \textcolor{red}{2.41\%}"),
        (44, r"D & 30.41\% & -2.66\%",
         r"D & \textcolor{red}{30.41\%} & \textcolor{red}{-2.66\%}"),
        (44, r"Total & 100.00\% & 2.34\%",
         r"\textbf{Total} & \textbf{100.00\%} & \textcolor{red}{\textbf{2.34\%}}"),

        # img-044: green opening/weighted rows and orange-outlined cash flows.
        (45, "Beginning assets (31 Aug) &  & 100 & 98.3 & 116.83 & 137.69 & 452.82",
         r"\textcolor{green}{Beginning assets (31 Aug)} &  & \textcolor{green}{100} & \textcolor{green}{98.3} & \textcolor{green}{116.83} & \textcolor{green}{137.69} & \textcolor{green}{452.82}"),
        (45, r"6 Sep & 0.80 &  & 16 &  & -5.5 & 10.5",
         r"6 Sep & \colorbox{orange!20}{0.80} &  & \colorbox{orange!20}{16} &  & \colorbox{orange!20}{-5.5} & \colorbox{orange!20}{10.5}"),
        (45, r"10 Sep & 0.67 & 12 &  &  &  & 12",
         r"10 Sep & \colorbox{orange!20}{0.67} & \colorbox{orange!20}{12} &  &  &  & \colorbox{orange!20}{12}"),
        (45, r"18 Sep & 0.40 &  &  &  & -18 & -18",
         r"18 Sep & \colorbox{orange!20}{0.40} &  &  &  & \colorbox{orange!20}{-18} & \colorbox{orange!20}{-18}"),
        (45, r"26 Sep & 0.13 &  & -7 &  & -3.5 & -10.5",
         r"26 Sep & \colorbox{orange!20}{0.13} &  & \colorbox{orange!20}{-7} &  & \colorbox{orange!20}{-3.5} & \colorbox{orange!20}{-10.5}"),
        (45, r"29 Sep & 0.03 &  & -2.5 &  &  & -2.5",
         r"29 Sep & \colorbox{orange!20}{0.03} &  & \colorbox{orange!20}{-2.5} &  &  & \colorbox{orange!20}{-2.5}"),
        (45, "Beginning assets + weighted cash flows &  & 108.00 & 110.08 & 116.83 & 125.62 & 460.54",
         r"\textcolor{green}{Beginning assets + weighted cash flows} &  & \textcolor{green}{108.00} & \textcolor{green}{110.08} & \textcolor{green}{116.83} & \textcolor{green}{125.62} & \textcolor{green}{460.54}"),
    )
    for image, before, after in changes:
        content = in_image(content, image, before, after)
    TARGET.write_text(content, encoding="utf-8")


if __name__ == "__main__":
    main()
