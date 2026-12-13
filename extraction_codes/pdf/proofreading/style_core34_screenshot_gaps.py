"""Final hand-checked emphasis for Core 3/4 editable screenshot transcriptions.

Run after style_core34.py and the dedicated Core 3 screenshot table passes.
Only style wrappers are inserted; no source words or numbers are changed.
"""

from __future__ import annotations

from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[3]
FILES = {
    3: ROOT / "extracted_files/Core 3 Performance Measurement 笔记.tex",
    4: ROOT / "extracted_files/Core 4 Derivatives and Risk Management 笔记.tex",
}


def replace(text: str, before: str, after: str, count: int = 1) -> str:
    actual = text.count(before)
    if actual != count:
        raise RuntimeError(f"Expected {count} occurrences of {before[:90]!r}; found {actual}")
    return text.replace(before, after, count)


def block(text: str, begin: str, next_marker: str) -> tuple[str, str, str]:
    start = text.find(begin)
    if start < 0:
        raise RuntimeError(f"Missing block {begin!r}")
    end = text.find(next_marker, start+len(begin))
    if end < 0:
        raise RuntimeError(f"Missing block end after {begin!r}")
    return text[:start], text[start:end], text[end:]


def core3(text: str) -> tuple[str, dict]:
    report = {"attribution_tables": 0, "capture_table": 0, "dispersion_rows": 0,
              "explanatory_phrases": 0}
    # Source images 1–8: all eight table headings are bold. The orange Example
    # caption and red outlined effect labels were not represented before.
    headers = (r"Sector & Portfolio weight \(w_i\) & Benchmark weight \(W_i\) & Portfolio return \(R_i\) & Benchmark return \(B_i\)"
               .replace(r"\(", r"\(").replace(r"\)", r"\)"))
    styled_headers = (r"\textbf{Sector} & \textbf{Portfolio weight \(w_i\)} & \textbf{Benchmark weight \(W_i\)}"
                      r" & \textbf{Portfolio return \(R_i\)} & \textbf{Benchmark return \(B_i\)}")
    text = replace(text, headers, styled_headers, 8)
    table_pattern = re.compile(r"\\begin\{tabular\}\{lcccc\}.*?\\end\{tabular\}", re.S)
    text, resized = table_pattern.subn(lambda m: r"\resizebox{\linewidth}{!}{"+m.group(0)+"}", text)
    if resized != 8:
        raise RuntimeError(f"Expected eight attribution tables; found {resized}")
    report["attribution_tables"] += 8
    for title in ("Attribution example", "Allocation effect preview",
                  "Security selection effect preview", "Interaction effect preview"):
        text = replace(text, rf"\paragraph*{{{title}}}",
                       rf"\paragraph*{{\textcolor{{orange}}{{\textbf{{{title}}}}}}}")
    for title in ("Allocation effect (BHB model)", "Allocation effect (BF model)",
                  "Security selection effect", "Interaction effect"):
        text = replace(text, rf"\paragraph*{{{title}}}",
                       rf"\paragraph*{{\fcolorbox{{red}}{{white}}{{\textbf{{{title}}}}}}}")
    # Source images 2–4 have red calculation annotations. These equations are
    # the corresponding editable transcription, so color the whole display.
    equations = (
        (r"R_{\mathrm{alloc}}=(20\%)(4\%)+(80\%)(2\%)=2.4\%,\qquad"
         "\n" r"R_{\mathrm{alloc}}-B=2.4\%-3\%=-0.6\%.", "allocation"),
        (r"R_{\mathrm{select}}=(50\%)(6\%)+(50\%)(-10\%)=-2\%,\qquad"
         "\n" r"R_{\mathrm{select}}-B=-2\%-3\%=-5\%.", "selection"),
        (r"\text{interaction effect}=-9.8\%-(-0.6\%)-(-5\%)=-4.2\%.", "interaction"),
    )
    for source, _ in equations:
        text = replace(text, source, rf"\textcolor{{red}}{{{source}}}")
    text = replace(text, "underweighted relative to the benchmark; technology was overweighted",
                   r"\textcolor{red}{underweighted relative to the benchmark; technology was overweighted}")

    # Source image 30: table captions and UC/DC result boxes.
    a, center, z = block(text, r"\paragraph*{Upside and downside capture example}",
                         r"\paragraph*{Equation from source page 23}")
    center = replace(center, r"\paragraph*{Upside and downside capture example}",
                     r"\paragraph*{\textcolor{orange}{\textbf{Upside and downside capture example}}}")
    center = replace(center,
                     r"Classify each month by the sign of benchmark return \(R(B)\);",
                     r"\textcolor{red}{Classify each month by the sign of benchmark return \(R(B)\);}")
    center = replace(center,
                     r"Month & Manager return \(R(m)\) & Benchmark return \(R(B)\) & Classification",
                     r"\textbf{Month} & \textbf{Manager return \(R(m)\)} & \textbf{Benchmark return \(R(B)\)} & \textbf{Classification}")
    center = replace(center, r"\(UC=72.8\%\)", r"\fcolorbox{green}{white}{\(UC=72.8\%\)}")
    center = replace(center, r"\(DC=59.8\%\)", r"\fcolorbox{green}{white}{\(DC=59.8\%\)}")
    text = a+center+z
    report["capture_table"] = 5

    # Source images 34, 35, 38: the explanation below each equation is visibly
    # bold; the cash-flow sign reminder on image 38 is red handwritten text.
    for before, after in (
        (r"Here \(r_{t,1}\) through \(r_{t,n}\) are the subperiod returns.",
         r"\textbf{Here \(r_{t,1}\) through \(r_{t,n}\) are the subperiod returns.}"),
        (r"\(V_1\) is the ending portfolio value and \(V_0\) is the beginning value.",
         r"\textbf{\(V_1\) is the ending portfolio value and \(V_0\) is the beginning value.}"),
        ("Cash inflows have a positive sign and cash outflows a negative sign.",
         r"\textcolor{red}{Cash inflows have a positive sign and cash outflows a negative sign.}"),
        (r"\(CD\) is the number of calendar days in the period; \(D_i\) is the number of days from the period's beginning to the cash flow \(CF_i\).",
         r"\textbf{\(CD\) is the number of calendar days in the period; \(D_i\) is the number of days from the period's beginning to the cash flow \(CF_i\).}"),
    ):
        text = replace(text, before, after)
        report["explanatory_phrases"] += 1

    # Source image 47: table header and all data values are bold in the source.
    a, middle, z = block(text, r"\paragraph*{Dispersion measures: Golden equity composites, full year 20XX}",
                         r"\subsection*{Source page 49}")
    middle = replace(middle,
                     r"Portfolio & Beginning value (\$) & 20XX return",
                     r"\textbf{Portfolio} & \textbf{Beginning value (\$)} & \textbf{20XX return}")
    for name, amount, performance in (
        ("A", "116,358", "2.95"), ("B", "80,836", "2.81"),
        ("C", "120,179", "2.76"), ("D", "87,250", "2.70"),
        ("E", "103,281", "2.62"), ("F", "113,071", "2.58"),
        ("G", "99,963", "2.52"), ("H", "106,870", "2.39"),
        ("I", "78,725", "2.33"), ("J", "61,869", "2.16"),
    ):
        before = rf"{name} & {amount} & {performance}\%"
        after = rf"\textbf{{{name}}} & \textbf{{{amount}}} & \textbf{{{performance}\%}}"
        middle = replace(middle, before, after)
        report["dispersion_rows"] += 1
    text = a+middle+z
    return text, report


def core4(text: str) -> tuple[str, dict]:
    report = {"blue_red_equity_risk": 0, "volatility_table": 0,
              "option_annotated_example": 0, "yellow_fx_table_values": 0}
    # Source page 34: the screenshot's navy headings and red position choices.
    a, middle, z = block(text, r"\section*{Original page 34}", r"\section*{Original page 35}")
    for before, after in (
        (r"{\small\noindent 股指期货合约\par}", r"{\small\noindent \textcolor{blue}{\textbf{股指期货合约}}\par}"),
        (r"{\small\noindent 如何管理权益风险?\par}", r"{\small\noindent \textcolor{blue}{\textbf{如何管理权益风险?}}\par}"),
        (r"{\small\noindent 预期股指会涨\par}", r"{\small\noindent \textcolor{blue}{\textbf{预期股指会涨}}\par}"),
        (r"{\small\noindent 预期股指会跌\par}", r"{\small\noindent \textcolor{blue}{\textbf{预期股指会跌}}\par}"),
        (r"{\small\noindent 做多\textcolor{red}{/long}股指期货合约\par}",
         r"{\small\noindent \textcolor{red}{做多/long股指期货合约}\par}"),
        (r"{\small\noindent 做空\textcolor{red}{/short}股指期货合约\par}",
         r"{\small\noindent \textcolor{red}{做空/short股指期货合约}\par}"),
    ):
        middle = replace(middle, before, after)
        report["blue_red_equity_risk"] += 1
    text = a+middle+z

    # Source page 43: strategy grid uses blue labels and red strategy choices.
    a, middle, z = block(text, r"\section*{Original page 43}", r"\section*{Original page 44}")
    for before, after in (
        ("剧烈下跌（波动率加大） & 保持稳定（波动率减小）",
         r"\textcolor{blue}{\textbf{剧烈下跌（波动率加大）}} & \textcolor{blue}{\textbf{保持稳定（波动率减小）}}"),
        (r"\textcolor{blue}{Volatility} \textcolor{blue}{futures}",
         r"\textcolor{blue}{\textbf{Volatility futures}}"),
        (r"\textcolor{blue}{Volatility} \textcolor{blue}{options}",
         r"\textcolor{blue}{\textbf{Volatility options}}"),
        ("Variance swaps &", r"\textcolor{blue}{\textbf{Variance swaps}} &"),
        ("Long futures & Short futures", r"\textcolor{red}{Long futures} & \textcolor{red}{Short futures}"),
    ):
        middle = replace(middle, before, after)
        report["volatility_table"] += 1
    text = a+middle+z

    # Source page 50: the question's red outline and red handwritten notes.
    a, middle, z = block(text, r"\section*{Original page 50}", r"\section*{Original page 51}")
    middle = replace(middle, r"\textcolor{red}{most} expensive",
                     r"\fcolorbox{red}{white}{most expensive}")
    annotation = ("批注：本币为 GBP，外币为 ZAR。BM 担心 ZAR 贬值、GBP 升值，即 ZAR/GBP 上升，"
                  "因此应该买入 GBP 看涨期权。ATM 为 50-delta，delta 为 0.5，比 25-delta 的价外看涨期权更贵。")
    middle = replace(middle, annotation, rf"\textcolor{{red}}{{{annotation}}}")
    report["option_annotated_example"] = 2
    text = a+middle+z

    # Source page 49: the data cells are filled yellow in both copies of the
    # MXN/GBP table; previous styling covered labels but left values plain.
    a, middle, z = block(text, r"\section*{Original page 49}", r"\section*{Original page 50}")
    table = re.compile(r"\\begin\{tabular\}\{lcc\}(.*?)\\end\{tabular\}", re.S)
    def color_values(match: re.Match) -> str:
        lines = match.group(1).splitlines(keepends=True)
        result = []
        for line in lines:
            if line.count("&") == 2 and not line.lstrip().startswith("&"):
                left, value1, value2 = line.split("&", 2)
                v1 = value1.strip()
                v2 = value2.split(r"\\", 1)[0].strip()
                if v1 and v2:
                    line = line.replace("& "+v1+" & "+v2,
                                        "& "+rf"\colorbox{{yellow!50}}{{{v1}}}"+" & "+rf"\colorbox{{yellow!50}}{{{v2}}}", 1)
                    report["yellow_fx_table_values"] += 2
            result.append(line)
        return match.group(0).replace(match.group(1), "".join(result), 1)
    middle, found = table.subn(color_values, middle)
    if found != 2:
        raise RuntimeError(f"Expected two MXN/GBP tables; found {found}")
    text = a+middle+z
    return text, report


def main() -> None:
    for core, path in FILES.items():
        text = path.read_text(encoding="utf-8")
        marker = f"% source-style-gap-pass: core{core}"
        if marker in text:
            print(f"Core {core}: screenshot gap pass already applied")
            continue
        if core == 3:
            updated, report = core3(text)
        else:
            updated, report = core4(text)
        updated = updated.replace(r"\begin{document}", marker+"\n"+r"\begin{document}", 1)
        path.write_text(updated, encoding="utf-8")
        print(f"Core {core}: {report}")


if __name__ == "__main__":
    main()
