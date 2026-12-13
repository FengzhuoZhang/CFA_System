"""Restore screenshot underlines, remaining color cues, and slide headings.

Run after the other Pathway screenshot styling passes. The underlined source
slides use red rules under black text; short nested LaTeX spans reproduce that
visible distinction without changing the transcribed words.
"""

from pathlib import Path

from style_pathway_screenshots_more import on_page


ROOT = Path(__file__).resolve().parents[3]
TARGET = ROOT / "extracted_files/Pathway-Portfolio Management 笔记.tex"
MARKER = "% Pathway screenshot underlines and remaining colors restored"


def red_underline(text: str) -> str:
    return r"\textcolor{red}{\underline{\textcolor{black}{" + text + "}}}"


def main() -> None:
    content = TARGET.read_text(encoding="utf-8")
    if MARKER in content:
        print("Pathway screenshot finishing emphasis already restored")
        return
    underlines = [
        # p45: red lines emphasize inputs and constraints while the text stays black.
        (45, '“Russell 1000"'),
        (45, "total capitalization"),
        (45, r"approximately \$20 trillion"),
        (45, "following constraints"),
        (45, "No investment"),
        (45, r"less than 0.015\%"),
        (45, "Maximum position size"),
        (45, "No position size"),
        (45, "The smaller securities"),
        (45, r"trade about 1\% of shares"),
        (45, "outstanding daily"),
        (96, "long volatility"),
        # p133's final calculation is red underlined in the source slide.
        (133, "Net gain"),
    ]
    for page, before in underlines:
        content = on_page(content, page, before, red_underline(before))
    changes = [
        # p69: red payoff cells in the original swap/swaption comparison.
        (69, r"Rate range & Swap & Swaption & Swaption collar\\\hline",
             r"\textbf{Rate range} & \textbf{Swap} & \textbf{Swaption} & \textbf{Swaption collar}\\\hline"),
        (69, r"\(r\leq3.6\%\) & \(3.8\%-r\) & \(3.6\%-r-1.45\%\) & \(3.6\%-r\)\\",
             r"\(r\leq3.6\%\) & \(\textcolor{red}{3.8\%-r}\) & \(3.6\%-r-1.45\%\) & \(3.6\%-r\)\\"),
        (69, r"\(3.6\%<r\leq3.8\%\) & \(3.8\%-r\) & \(-1.45\%\) & 0\\",
             r"\(3.6\%<r\leq3.8\%\) & \(\textcolor{red}{3.8\%-r}\) & \(-1.45\%\) & 0\\"),
        (69, r"\(3.8\%<r\leq4.25\%\) & \(3.8\%-r\) (loss) & \(-1.45\%\) & 0\\",
             r"\(3.8\%<r\leq4.25\%\) & \(3.8\%-r\) (loss) & \(-1.45\%\) & \textcolor{red}{0}\\"),
        (69, r"\(4.25\%<r\leq5.7\%\) & \(3.8\%-r\) (loss) & \(-1.45\%\) & \(4.25\%-r\) (loss)\\",
             r"\(4.25\%<r\leq5.7\%\) & \(3.8\%-r\) (loss) & \(-1.45\%\) & \textcolor{red}{\(4.25\%-r\) (loss)}\\"),
        (69, r"\(r>5.7\%\) & \(3.8\%-r\) (loss) & \(-1.45\%\) & \(4.25\%-r\) (loss)\\",
             r"\(r>5.7\%\) & \(3.8\%-r\) (loss) & \textcolor{red}{\(-1.45\%\)} & \(4.25\%-r\) (loss)\\"),
        # p98: the complete portfolio row is framed in red in the screenshot.
        (98, r"Tenor & Active portfolio & Benchmark index & Difference\\\hline",
             r"\textbf{Tenor} & \textbf{Active portfolio} & \textbf{Benchmark index} & \textbf{Difference}\\\hline"),
        (98, r"Portfolio & 6.115 & 7.335 & -1.220\\",
             r"\colorbox{red!12}{Portfolio} & \colorbox{red!12}{6.115} & \colorbox{red!12}{7.335} & \colorbox{red!12}{-1.220}\\"),
        (98, "The sum of key-rate durations is effective duration",
             r"\textcolor{red}{The sum of key-rate durations is effective duration}"),
        # p133: source callouts frame the duration-matched notional and gains.
        (133, "five-year notional is", r"\colorbox{red!12}{five-year notional} is"),
        (133, "five-year long-risk leg loses", r"\colorbox{red!12}{five-year long-risk leg loses}"),
        (133, "ten-year short-risk leg gains", r"\colorbox{red!12}{ten-year short-risk leg gains}"),
        (133, "The annotation emphasizes matching notional by duration.",
             r"\textcolor{red}{The annotation emphasizes matching notional by duration.}"),
        (133, "The Chinese annotation asks for a qualitative explanation of the gain or loss from spread changes.",
             r"\textcolor{red}{The Chinese annotation asks for a qualitative explanation of the gain or loss from spread changes.}"),
        # p162: the five Chinese strategy annotations are red in the table.
        (162, "(按部就班)", r"(\textcolor{red}{按部就班})"),
        (162, "(伺机而动)", r"(\textcolor{red}{伺机而动})"),
        (162, "(尽快交易)", r"(\textcolor{red}{尽快交易})"),
        (162, "(偷偷交易)", r"(\textcolor{red}{偷偷交易})"),
        (162, "智能比价", r"\textcolor{red}{智能比价}"),
        # p164--165: each repeated slide heading is orange, heavy text.
        (164, r"{\small\noindent Example:\par}",
             r"{\small\noindent \textcolor{orange!85!yellow}{\textbf{Example:}}\par}", 3),
        (165, r"{\small\noindent Example:\par}",
             r"{\small\noindent \textcolor{orange!85!yellow}{\textbf{Example:}}\par}", 3),
    ]
    for change in changes:
        content = on_page(content, *change)
    content = content.replace(r"\begin{document}", MARKER + "\n" + r"\begin{document}", 1)
    TARGET.write_text(content, encoding="utf-8")
    print(f"Styled {len(underlines)} red underlines and {len(changes)} other screenshot passages")


if __name__ == "__main__":
    main()
