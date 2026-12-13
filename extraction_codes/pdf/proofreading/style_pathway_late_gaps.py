"""Restore final visible emphasis in Pathway source screenshots, pages 91--170.

Run after the existing Pathway screenshot passes. Every replacement is scoped to
an original PDF page, verified before writing, and guarded by a document marker.
The source text and order are unchanged.
"""

from pathlib import Path
import re

from style_pathway_screenshots_more import on_page


ROOT = Path(__file__).resolve().parents[3]
TARGET = ROOT / "extracted_files/Pathway-Portfolio Management 笔记.tex"
MARKER = "% Pathway late screenshot gap audit (pages 91--170)"
PAGE = re.compile(r"\\section\*\{Original page (\d+)\}\n")


def style_choice_letters(content: str, page: int, expected: int) -> str:
    """Color the A/B/C labels in one visually checked source question page."""
    markers = list(PAGE.finditer(content))
    match = next((item for item in markers if int(item.group(1)) == page), None)
    if match is None:
        raise RuntimeError(f"Original page {page} missing")
    index = markers.index(match)
    end = markers[index + 1].start() if index + 1 < len(markers) else len(content)
    block = content[match.end():end]
    block, count = re.subn(
        r"(\{\\small\\noindent )([ABC])\.",
        lambda m: m.group(1) + r"\textcolor{red}{" + m.group(2) + ".}",
        block,
    )
    if count != expected:
        raise RuntimeError(f"Page {page}: expected {expected} choice labels, found {count}")
    return content[:match.end()] + block + content[end:]


def main() -> None:
    content = TARGET.read_text(encoding="utf-8")
    if MARKER in content:
        print("Pathway late screenshot gaps already styled")
        return

    changes = [
        # p91--94: embedded butterfly/flattener example tables and solutions.
        (91, r"Tenor & Yield & Price & Notional (€m) & Modified duration & BPV & Convexity\\\hline",
         r"\textbf{Tenor} & \textbf{Yield} & \textbf{Price} & \textbf{Notional (€m)} & \textbf{Modified duration} & \textbf{BPV} & \textbf{Convexity}\\\hline"),
        (91, r"Tenor & Yield & Price & Notional (€m) & Modified duration & Convexity\\\hline",
         r"\textbf{Tenor} & \textbf{Yield} & \textbf{Price} & \textbf{Notional (€m)} & \textbf{Modified duration} & \textbf{Convexity}\\\hline"),
        (92, r"Tenor & Coupon & Yield & Price & Modified duration & Convexity\\\hline",
         r"\textbf{Tenor} & \textbf{Coupon} & \textbf{Yield} & \textbf{Price} & \textbf{Modified duration} & \textbf{Convexity}\\\hline"),
        (93, "2. Bis correct", r"\textbf{2. Bis correct}"),
        (94, "3. Ais correct.", r"\textbf{3. Ais correct.}"),
        (94, "• Cis correct.", r"• \textbf{Cis correct.}"),
        # p97--103: source screenshots consistently set solution labels and
        # comparison-table headings in heavy type.
        (97, "Cis correct", r"\textbf{Cis correct}"),
        (97, r"\[\sum_{k=1}^{n}\mathrm{KeyRateDur}_k=\mathrm{EffDur}.\]",
         r"\[\boldsymbol{\sum_{k=1}^{n}\mathrm{KeyRateDur}_k=\mathrm{EffDur}.}\]"),
        (98, "• Ais correct", r"• \textbf{Ais correct}"),
        (98, "2. Bis correct", r"\textbf{2. Bis correct}"),
        (99, "3. Ais correct", r"\textbf{3. Ais correct}"),
        (99, r"R_{DC}&=(1+R_{FC})(1+R_{FX})-1",
         r"\boldsymbol{R_{DC}}&=\boldsymbol{(1+R_{FC})(1+R_{FX})-1}"),
        (99, r"R_{DC}&=\sum_i\omega_i(1+R_{FC,i})(1+R_{FX,i})-1",
         r"\boldsymbol{R_{DC}}&=\boldsymbol{\sum_i\omega_i(1+R_{FC,i})(1+R_{FX,i})-1}"),
        (100, r"\[F_{T,DC/FC}=S_{0,DC/FC}\frac{(1+r_{DC})^{T}}{(1+r_{FC})^{T}}.\]",
         r"\[\boldsymbol{F_{T,DC/FC}=S_{0,DC/FC}\frac{(1+r_{DC})^{T}}{(1+r_{FC})^{T}}.}\]"),
        (101, r"\[E(S_{T,DC/FC})=S_{0,DC/FC}\frac{(1+r_{DC})^{T}}{(1+r_{FC})^{T}}.\]",
         r"\[\boldsymbol{E(S_{T,DC/FC})=S_{0,DC/FC}\frac{(1+r_{DC})^{T}}{(1+r_{FC})^{T}}.}\]"),
        (101, r"Strategy & Purchase & Sell / borrow & Expected unhedged return\\\hline",
         r"\textbf{Strategy} & \textbf{Purchase} & \textbf{Sell / borrow} & \textbf{Expected unhedged return}\\\hline"),
        (101, "Receive-fixed / pay-fixed &", r"\textbf{Receive-fixed / pay-fixed} &"),
        (101, "Receive-fixed / pay-floating &", r"\textbf{Receive-fixed / pay-floating} &"),
        (101, "Receive-floating / pay-fixed &", r"\textbf{Receive-floating / pay-fixed} &"),
        (101, "Receive-floating / pay-floating &", r"\textbf{Receive-floating / pay-floating} &"),
        (102, "Cis correct", r"\textbf{Cis correct}"),
        (102, r"Tenor & Coupon & Price & Modified duration & Convexity\\\hline",
         r"\textbf{Tenor} & \textbf{Coupon} & \textbf{Price} & \textbf{Modified duration} & \textbf{Convexity}\\\hline"),
        (103, r"Scenario & A: price change & A: value change & B: price change & B: value change\\\hline",
         r"\textbf{Scenario} & \textbf{A: price change} & \textbf{A: value change} & \textbf{B: price change} & \textbf{B: value change}\\\hline"),
        (103, r"Statistic & Bullet & Barbell\\\hline",
         r"\textbf{Statistic} & \textbf{Bullet} & \textbf{Barbell}\\\hline"),
        # p118--128: empirical/spread-duration examples and credit tables.
        (118, "• A is correct.", r"• \textbf{A is correct.}"),
        (120, "Solution to 1", r"\textbf{Solution to 1}"),
        (120, "Solution to 2", r"\textbf{Solution to 2}"),
        (120, "Solution to 3", r"\textbf{Solution to 3}"),
        (123, r"Ratio & Advantage & Disadvantage\\\hline",
         r"\textbf{Ratio} & \textbf{Advantage} & \textbf{Disadvantage}\\\hline"),
        (123, "EBITDA / total assets &", r"\textbf{EBITDA / total assets} &"),
        (123, "Debt / capital &", r"\textbf{Debt / capital} &"),
        (123, "EBITDA / interest expense &", r"\textbf{EBITDA / interest expense} &"),
        (125, r"\[\text{Expected excess return}\approx\mathrm{Spread}\times t-\mathrm{EffSpreadDur}\times\Delta\mathrm{Spread}-\mathrm{POD}\times\mathrm{LGD}\times t.\]",
         r"\[\boldsymbol{\text{Expected excess return}\approx\mathrm{Spread}\times t-\mathrm{EffSpreadDur}\times\Delta\mathrm{Spread}-\mathrm{POD}\times\mathrm{LGD}\times t.}\]"),
        (125, r"Issuer & Rating & Effective spread duration & YTM & Credit spread\\\hline",
         r"\textbf{Issuer} & \textbf{Rating} & \textbf{Effective spread duration} & \textbf{YTM} & \textbf{Credit spread}\\\hline"),
        (127, r"\begin{tabular}{lrrrrr}", r"\resizebox{\linewidth}{!}{\begin{tabular}{lrrrrr}"),
        (127, r"Rating & Current OAS & Expected $\Delta$OAS & EffSpreadDur & Expected loss (POD $\times$ LGD) & Expected excess return\\\hline",
         r"\textbf{Rating} & \textbf{Current OAS} & \textbf{Expected $\Delta$OAS} & \textbf{EffSpreadDur} & \textbf{Expected loss (POD $\times$ LGD)} & \textbf{Expected excess return}\\\hline"),
        (127, r"\end{tabular}", r"\end{tabular}}"),
        (128, r"Factor & Rationale & Measure used\\\hline",
         r"\textbf{Factor} & \textbf{Rationale} & \textbf{Measure used}\\\hline"),
        (128, "Carry &", r"\textbf{Carry} &"),
        (128, "Defensive &", r"\textbf{Defensive} &"),
        (128, "Momentum &", r"\textbf{Momentum} &"),
        (128, "Value &", r"\textbf{Value} &"),
        (130, r"\[\text{CDS price}\approx\text{Notional}\left[1+(\text{Fixed coupon}-\text{CDS spread})\mathrm{EffSpreadDur}_{CDS}\right].\]",
         r"\[\boldsymbol{\text{CDS price}\approx\text{Notional}\left[1+(\text{Fixed coupon}-\text{CDS spread})\mathrm{EffSpreadDur}_{CDS}\right].}\]"),
        (131, r"\%\Delta\mathrm{Price}^{\text{CDS spread}}&\approx-\Delta\mathrm{CDSSpread}\times\mathrm{EffSpreadDur}_{CDS}",
         r"\boldsymbol{\%\Delta\mathrm{Price}^{\text{CDS spread}}}&\approx\boldsymbol{-\Delta\mathrm{CDSSpread}\times\mathrm{EffSpreadDur}_{CDS}}"),
        (131, r"\Delta\mathrm{Price}^{\text{CDS spread}}&\approx\mathrm{NP}\left(-\Delta\mathrm{CDSSpread}\times\mathrm{EffSpreadDur}_{CDS}\right)",
         r"\boldsymbol{\Delta\mathrm{Price}^{\text{CDS spread}}}&\approx\boldsymbol{\mathrm{NP}\left(-\Delta\mathrm{CDSSpread}\times\mathrm{EffSpreadDur}_{CDS}\right)}"),
        # Later questions and execution-cost examples.
        (143, "Answer is C", r"\textbf{Answer is C}"),
        (146, "C is correct.", r"\textbf{C is correct.}"),
        (148, "Cis correct.", r"\textbf{Cis correct.}"),
        (165, "1. Execution cost:", r"1. \textcolor{red}{Execution cost}:"),
        (165, "2.Opportunity cost:", r"2.\textcolor{blue}{Opportunity cost}:"),
        (165, "3. Fixed fees:", r"3. \textcolor{blue}{Fixed fees}:"),
        (165, "1. Delay cost:", r"1. \textcolor{red}{Delay cost}:"),
        (165, "2. Trading cost:", r"2. \textcolor{red}{Trading cost}:"),
        # p167 screenshot contains an orange heavy-type heading omitted by
        # the earlier prose transcription. Restore that exact source heading.
        (167, r"A manager executes a buy order at \$30.50; the arrival price was \$30.00.",
         "{\\small\\noindent \\textcolor{orange!85!yellow}{\\textbf{Example:}}\\par}\n"
         r"A manager executes a buy order at \$30.50; the arrival price was \$30.00."),
        (170, r"Time to cash & Liquidity classification & Budget (portfolio share)\\\hline",
         r"\textbf{Time to cash} & \textbf{Liquidity classification} & \textbf{Budget (portfolio share)}\\\hline"),
        (170, r"Asset class & Class allocation & Investment allocation & Vehicle & Highly liquid & Liquid & Semi-liquid & Illiquid\\\hline",
         r"\textbf{Asset class} & \textbf{Class allocation} & \textbf{Investment allocation} & \textbf{Vehicle} & \textbf{Highly liquid} & \textbf{Liquid} & \textbf{Semi-liquid} & \textbf{Illiquid}\\\hline"),
    ]
    for change in changes:
        content = on_page(content, *change)

    # These red A/B/C labels are visible in the source question screenshots.
    choice_pages = {93: 6, 94: 3, 97: 3, 98: 6, 99: 3, 102: 3, 118: 3, 143: 3, 146: 3, 148: 3}
    for page, count in choice_pages.items():
        content = style_choice_letters(content, page, count)

    content = content.replace(r"\begin{document}", MARKER + "\n" + r"\begin{document}", 1)
    TARGET.write_text(content, encoding="utf-8")
    print(f"Styled {len(changes)} passages and {sum(choice_pages.values())} choice labels")


if __name__ == "__main__":
    main()
