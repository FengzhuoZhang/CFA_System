"""Restore visible emphasis in Pathway screenshot transcriptions.

The original slides are embedded as raster images in the source PDF. Their
proofread text is already transcribed in the LaTeX document. These scoped
replacements restore colors and heavy type where the source is unambiguous.
Run after style_pathway.py and style_pathway_screenshots.py.
"""

from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[3]
TARGET = ROOT / "extracted_files/Pathway-Portfolio Management 笔记.tex"
MARKER = "% Pathway screenshot emphasis restored from source image pixels"
PAGE = re.compile(r"\\section\*\{Original page (\d+)\}\n")


def on_page(content: str, page: int, before: str, after: str, expected_count: int = 1) -> str:
    markers = list(PAGE.finditer(content))
    match = next((item for item in markers if int(item.group(1)) == page), None)
    if match is None:
        raise RuntimeError(f"Original page {page} missing")
    index = markers.index(match)
    end = markers[index + 1].start() if index + 1 < len(markers) else len(content)
    block = content[match.end():end]
    count = block.count(before)
    if count != expected_count:
        raise RuntimeError(f"Page {page}: expected {expected_count} matches, found {count}: {before!r}")
    return content[:match.end()] + block.replace(before, after, expected_count) + content[end:]


def main() -> None:
    content = TARGET.read_text(encoding="utf-8")
    if MARKER in content:
        print("Additional Pathway screenshot emphasis already restored")
        return
    if r"\usepackage{xcolor}" not in content:
        raise RuntimeError("Run native Pathway style restoration first")
    changes = [
        # p48: the slide uses heavy table headings and red side annotations.
        (48, r" & Long Positions & Short Positions & Cash & Gross Exposure & Net Exposure\\\hline",
             r" & \textbf{Long Positions} & \textbf{Short Positions} & \textbf{Cash} & \textbf{Gross Exposure} & \textbf{Net Exposure}\\\hline"),
        (48, "Long/short 本质上是“两阿尔法策略”，赚 long 的阿尔法，也赚 short 的阿尔法。Gross exposure 就是总的风险的暴露程度。",
             r"\textcolor{red}{Long/short 本质上是“两阿尔法策略”，赚 long 的阿尔法，也赚 short 的阿尔法。Gross exposure 就是总的风险的暴露程度。}"),
        # p51: the liability type labels are bold; the risk measures are red.
        (51, r"Liability Type & Amount of Cash Outlay & Timing of Cash Outlay & Examples & Measure of Interest Rate Risk\\\hline",
             r"\textbf{Liability Type} & \textbf{Amount of Cash Outlay} & \textbf{Timing of Cash Outlay} & \textbf{Examples} & \textbf{Measure of Interest Rate Risk}\\\hline"),
        (51, "Type I & Known", r"\textbf{Type I} & Known"),
        (51, "Type II & Known", r"\textbf{Type II} & Known"),
        (51, "Type III & Uncertain", r"\textbf{Type III} & Uncertain"),
        (51, "Type IV & Uncertain", r"\textbf{Type IV} & Uncertain"),
        (51, "MacDur, ModDur, money duration, and PVBP",
             r"\textcolor{red}{MacDur, ModDur, money duration}, and \textcolor{red}{PVBP}"),
        (51, "Effective duration needed", r"\textcolor{red}{Effective duration} needed"),
        # p84: the slide highlights the period counts and interest rates in red.
        (84, "Coupon income is", r"\textbf{Coupon income} is"),
        (84, "Price appreciation is", r"\textbf{Price appreciation} is"),
        (84, r"\(N=20\)", r"\(N=\textcolor{red}{20}\)"),
        (84, r"\(N=19\)", r"\(N=\textcolor{red}{19}\)"),
        (84, r"\(I/Y=2.9535\%/2\)", r"\(I/Y=\textcolor{red}{2.9535}\%/2\)"),
        (84, r"\(I/Y=2.4535\%/2\)", r"\(I/Y=\textcolor{red}{2.4535}\%/2\)"),
        # p86 and p89: red strategy cues and bold table labels.
        (86, r"Goal & Strategy & Description & Return concerns\\\hline",
             r"\textbf{Goal} & \textbf{Strategy} & \textbf{Description} & \textbf{Return concerns}\\\hline"),
        (86, "Synthetically increase portfolio duration & Long futures position",
             r"Synthetically \textcolor{red}{increase portfolio duration} & \textcolor{red}{\textbf{Long}} \textbf{futures position}"),
        (86, "Synthetically increase portfolio duration & Receive-fixed swap",
             r"Synthetically \textcolor{red}{increase portfolio duration} & \textcolor{red}{\textbf{Receive-fixed}} \textbf{swap}"),
        (89, r"Strategy & Description & Expected excess return\\\hline",
             r"\textbf{Strategy} & \textbf{Description} & \textbf{Expected excess return}\\\hline"),
        (89, "Cash bond purchase (\"bullet\") & Extend duration with longer-dated bonds",
             r'\textbf{Cash bond purchase ("bullet")} & Extend duration with \textcolor{red}{longer-dated} bonds'),
        (89, "Receive-fixed swap & Fixed-rate receiver", r"\textbf{Receive-fixed swap} & Fixed-rate receiver"),
        (89, "Long futures position & Purchase contract", r"\textbf{Long futures position} & Purchase contract"),
        # p96: source table sets each strategy in bold and its impact cue in red.
        (96, r"Yield expectation & Strategy & Portfolio impact\\\hline",
             r"\textbf{Yield expectation} & \textbf{Strategy} & \textbf{Portfolio impact}\\\hline"),
        (96, r"Decrease & Long bond call option & Increase duration and convexity\\",
             r"Decrease & \textbf{Long bond call option} & \textcolor{red}{Increase} duration and convexity\\"),
        (96, r"Increase & Long bond put option & Decrease duration and convexity\\",
             r"Increase & \textbf{Long bond put option} & \textcolor{red}{Decrease} duration and convexity\\"),
        (96, r"Decrease & Long receiver swaption & Increase duration and convexity\\",
             r"Decrease & \textbf{Long receiver swaption} & \textcolor{red}{Increase} duration and convexity\\"),
        (96, r"Increase & Long payer swaption & Decrease duration and convexity\\",
             r"Increase & \textbf{Long payer swaption} & \textcolor{red}{Decrease} duration and convexity\\"),
        (96, r"Decrease & Long call option on bond future & Increase duration and convexity\\",
             r"Decrease & \textbf{Long call option on bond future} & \textcolor{red}{Increase} duration and convexity\\"),
        (96, r"Increase & Long put option on bond future & Decrease duration and convexity\\",
             r"Increase & \textbf{Long put option on bond future} & \textcolor{red}{Decrease} duration and convexity\\"),
        # p103: source sentence has red assumption and red/blue return labels.
        (103, "assuming no shift in the yield curve", r"\textcolor{red}{assuming no shift in the yield curve}"),
        (103, r"\(R_{FC}\)", r"\(\textcolor{red}{R_{FC}}\)"),
        (103, r"\(R_{FX}\)", r"\(\textcolor{blue}{R_{FX}}\)"),
        # p107: source row uses blue at the ends and red in the middle.
        (107, "Credit spread slope & Stable for high grade; inverted for low ratings & Steeper for both higher and lower ratings & Steeper for both higher and lower ratings & Flatter for high grade; inverted for low ratings",
             r"\textbf{Credit spread slope} & \textcolor{blue}{Stable for high grade; inverted for low ratings} & \textcolor{red}{Steeper for both higher and lower ratings} & \textcolor{red}{Steeper for both higher and lower ratings} & \textcolor{blue}{Flatter for high grade; inverted for low ratings}"),
        (107, "Economic activity &", r"\textbf{Economic activity} &"),
        (107, "Corporate profitability &", r"\textbf{Corporate profitability} &"),
        (107, "Corporate leverage &", r"\textbf{Corporate leverage} &"),
        (107, "Corporate defaults &", r"\textbf{Corporate defaults} &"),
        (107, "Credit spread level &", r"\textbf{Credit spread level} &"),
        # p109 and p111: concluding red source phrases.
        (109, "The G-spread better captures this case", r"\textcolor{red}{The G-spread better captures this case}"),
        (111, "Their difference largely reflects the outstanding bond's premium or discount.",
             r"\textcolor{red}{Their difference largely reflects the outstanding bond's premium or discount.}"),
        # p113 comparison matrix: red maturity and relative measure cues.
        (113, r"Measure & Comparison & Maturity & Type & Option risk\\\hline",
             r"\textbf{Measure} & \textbf{Comparison} & \textbf{Maturity} & \textbf{Type} & \textbf{Option risk}\\\hline"),
        (113, "Yield spread & Point versus point & Mismatch possible & Absolute",
             r"\textbf{Yield spread} & Point versus point & \textcolor{red}{Mismatch} possible & Absolute"),
        (113, "I-spread & Point versus point & Matched & Relative",
             r"\textbf{I-spread} & Point versus point & Matched & \textcolor{red}{Relative}"),
        (113, "ASW & Point versus point & Matched & Relative",
             r"\textbf{ASW} & Point versus point & Matched & \textcolor{red}{Relative}"),
        (113, "CDS basis & Z-spread versus CDS spread & Matched & Relative",
             r"\textbf{CDS basis} & Z-spread versus CDS spread & Matched & \textcolor{red}{Relative}"),
        (113, "OAS uses a valuation tree to remove that risk and is the most appropriate credit-risk spread",
             r"OAS uses a valuation tree to remove that risk and is the \textcolor{red}{most appropriate credit-risk spread}"),
        # p115 and p116: exact red phrases from FRN source slides.
        (115, "the FRN trades above par", r"the FRN \textcolor{red}{trades above par}"),
        (115, r"FRN price & QM versus DM\\\hline", r"\textbf{FRN price} & \textbf{QM versus DM}\\\hline"),
        (116, r"Quoted margin (QM) & Discount margin (DM) & Zero-discount margin (Z-DM) & Zero-volatility spread (Z-spread)\\\hline",
             r"\textbf{Quoted margin (QM)} & \textbf{Discount margin (DM)} & \textbf{Zero-discount margin (Z-DM)} & \textbf{Zero-volatility spread (Z-spread)}\\\hline"),
        (116, r"\multicolumn{3}{l}{Floating-rate note}", r"\multicolumn{3}{l}{\textcolor{red}{Floating-rate note}}"),
        (116, "Unchanged &", r"\textcolor{red}{Unchanged} &"),
        (116, "Based on MRR forward curve & Based on spot-rate curve",
             r"Based on \textcolor{red}{MRR forward curve} & Based on \textcolor{red}{spot-rate curve}"),
        (116, "Does not capture changes in credit risk over time & Assumes a flat MRR zero curve & More complex calculation; yield spread does not match FRN cash flows",
             r"\textcolor{red}{Does not capture changes} in credit risk over time & Assumes a \textcolor{red}{flat MRR zero curve} & More \textcolor{red}{complex} calculation; yield spread \textcolor{red}{does not match} FRN cash flows"),
    ]
    for page, before, after in changes:
        content = on_page(content, page, before, after)
    content = content.replace(r"\begin{document}", MARKER + "\n" + r"\begin{document}", 1)
    TARGET.write_text(content, encoding="utf-8")
    print(f"Styled {len(changes)} additional Pathway screenshot passages")


if __name__ == "__main__":
    main()
