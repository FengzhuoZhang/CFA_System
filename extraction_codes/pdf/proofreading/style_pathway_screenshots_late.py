"""Restore colored and bold emphasis in later Pathway screenshot transcriptions.

Run after `style_pathway_screenshots_more.py`. Every replacement is scoped to
the source page and checked for a single occurrence before any file is saved.
"""

from pathlib import Path

from style_pathway_screenshots_more import on_page


ROOT = Path(__file__).resolve().parents[3]
TARGET = ROOT / "extracted_files/Pathway-Portfolio Management 笔记.tex"
MARKER = "% Pathway late screenshot emphasis restored from source image pixels"


def main() -> None:
    content = TARGET.read_text(encoding="utf-8")
    if MARKER in content:
        print("Late Pathway screenshot emphasis already restored")
        return
    changes = [
        # p130: source table has bold headings and red premium formulas.
        (130, r"Description & Up-front premium\\\hline",
              r"\textbf{Description} & \textbf{Up-front premium}\\\hline"),
        (130, r"\((\text{fixed coupon}-\text{CDS spread})\times\mathrm{EffSpreadDur}_{CDS}\)",
              r"\(\textcolor{red}{(\text{fixed coupon}-\text{CDS spread})}\times\textcolor{red}{\mathrm{EffSpreadDur}_{CDS}}\)"),
        (130, r"\((\text{CDS spread}-\text{fixed coupon})\times\mathrm{EffSpreadDur}_{CDS}\)",
              r"\(\textcolor{red}{(\text{CDS spread}-\text{fixed coupon})}\times\textcolor{red}{\mathrm{EffSpreadDur}_{CDS}}\)"),
        # p131: source's borrower contrasts are red, instrument names bold.
        (131, r"Instrument & Description & Targeted return\\\hline",
              r"\textbf{Instrument} & \textbf{Description} & \textbf{Targeted return}\\\hline"),
        (131, "Single-name CDS & CDS on one borrower", r"\textbf{Single-name CDS} & CDS on \textcolor{red}{one borrower}"),
        (131, "Index-based CDS & CDS on a group of borrowers", r"\textbf{Index-based CDS} & CDS on a \textcolor{red}{group of borrowers}"),
        # p134: the Chinese annotation and direction words are red in source.
        (134, "批注：即 option on CDS，买入一个权利，未来可以进入 CDS 合约。",
              r"\textcolor{red}{批注：即 option on CDS，买入一个权利，未来可以进入 CDS 合约。}"),
        (134, r"Instrument & Description & Targeted return & Exposure\\\hline",
              r"\textbf{Instrument} & \textbf{Description} & \textbf{Targeted return} & \textbf{Exposure}\\\hline"),
        (134, "Payer option on CDS index & Buyer pays a premium for the right to buy protection",
              r"\textbf{Payer option on CDS index} & Buyer pays a premium for the \textcolor{red}{right to buy protection}"),
        (134, "Receiver option on CDS index & Buyer pays a premium for the right to sell protection",
              r"\textbf{Receiver option on CDS index} & Buyer pays a premium for the \textcolor{red}{right to sell protection}"),
        (134, "& Short credit-spread exposure", r"& \textcolor{red}{Short} credit-spread exposure"),
        (134, "& Long credit-spread exposure", r"& \textcolor{red}{Long} credit-spread exposure"),
        # p137: red benchmark and blue spread cues in the earlier solution slide.
        (137, "Incremental coupon income is", r"\textbf{Incremental coupon income} is"),
        (137, r"\$87,500 comes from benchmark yields", r"\$87,500 comes from \textcolor{red}{benchmark yields}"),
        (137, r"\$75,000 from credit spreads", r"\$75,000 from \textcolor{blue}{credit spreads}"),
        # p138: two explicitly red calculation labels, bold key strategy.
        (138, "sells ten-year CDS protection", r"\textbf{sells ten-year CDS protection}"),
        (138, "then terminates the position after one year", r"then \textbf{terminates the position after one year}"),
        (138, "One year's fixed coupon", r"One year's \textcolor{red}{fixed coupon}"),
        (138, "Solution, CDS price change.", r"Solution, \textcolor{red}{CDS price change}."),
        (138, "The protection seller's price-appreciation gain", r"The protection seller's \textcolor{red}{price-appreciation gain}"),
        # p139: source question marks the two key scenario assumptions in red.
        (139, "with unchanged spreads", r"with \textcolor{red}{unchanged spreads}"),
        (139, r"with OAS and expected loss rising 50\%",
              r"with \textcolor{red}{OAS and expected loss rising} 50\%"),
        # p140: source red excess spreads, change in OAS, and new losses.
        (140, r"Rating & Current OAS & Expected loss & Excess spread\\\hline",
              r"\textbf{Rating} & \textbf{Current OAS} & \textbf{Expected loss} & \textcolor{red}{\textbf{Excess spread}}\\\hline"),
        (140, r"A & 1.05\% & 0.06\% & 0.99\%\\",
              r"A & 1.05\% & 0.06\% & \textcolor{red}{0.99\%}\\"),
        (140, r"Baa & 1.35\% & 0.30\% & 1.05\%\\",
              r"Baa & 1.35\% & 0.30\% & \textcolor{red}{1.05\%}\\"),
        (140, r"Ba & 2.45\% & 0.60\% & 1.85\%\\",
              r"Ba & 2.45\% & 0.60\% & \textcolor{red}{1.85\%}\\"),
        (140, r"B & 3.50\% & 3.00\% & 0.50\%\\",
              r"B & 3.50\% & 3.00\% & \textcolor{red}{0.50\%}\\"),
        (140, r"Rating & Current OAS & $\Delta$OAS & EffSpreadDur & Original loss & New loss & Excess spread\\\hline",
              r"\textbf{Rating} & \textbf{Current OAS} & \textcolor{red}{\textbf{$\Delta$OAS}} & \textbf{EffSpreadDur} & \textbf{Original loss} & \textcolor{red}{\textbf{New loss}} & \textbf{Excess spread}\\\hline"),
        (140, r"A & 1.05\% & 0.525\% & 5.5 & 0.06\% & 0.09\% & -1.928\%\\",
              r"A & 1.05\% & \textcolor{red}{0.525\%} & 5.5 & 0.06\% & \textcolor{red}{0.09\%} & -1.928\%\\"),
        (140, r"Baa & 1.35\% & 0.675\% & 6.0 & 0.30\% & 0.45\% & -3.150\%\\",
              r"Baa & 1.35\% & \textcolor{red}{0.675\%} & 6.0 & 0.30\% & \textcolor{red}{0.45\%} & -3.150\%\\"),
        (140, r"Ba & 2.45\% & 2.450\% & 4.5 & 0.60\% & 1.20\% & -9.775\%\\",
              r"Ba & 2.45\% & \textcolor{red}{2.450\%} & 4.5 & 0.60\% & \textcolor{red}{1.20\%} & -9.775\%\\"),
        (140, r"B & 3.50\% & 3.500\% & 4.0 & 3.00\% & 6.00\% & -16.50\%\\",
              r"B & 3.50\% & \textcolor{red}{3.500\%} & 4.0 & 3.00\% & \textcolor{red}{6.00\%} & -16.50\%\\"),
        # p141: source directional trades and gain/loss cues are red.
        (141, "sells protection on the CDX IG Index and buys protection on the CDX HY Index",
              r"\textcolor{red}{sells protection on the CDX IG Index} and \textcolor{red}{buys protection on the CDX HY Index}"),
        (141, "the IG position gains", r"the IG position \textcolor{red}{gains}"),
        (141, "the HY position gains", r"the HY position \textcolor{red}{gains}"),
        (141, "Net annual premium paid", r"Net annual premium \textcolor{red}{paid}"),
        (141, "The IG position loses", r"The IG position \textcolor{red}{loses}"),
        (141, "the short CDX HY position gains", r"the short CDX HY position \textcolor{red}{gains}"),
        # p144: source table's debt/loan categories and applications use red/blue.
        (144, r"Instrument & Description & Exposure & Portfolio application\\\hline",
              r"\textbf{Instrument} & \textbf{Description} & \textbf{Exposure} & \textbf{Portfolio application}\\\hline", 2),
        (144, "Collateralized debt obligations (CDOs) & Fixed-income securities backed by diversified debt obligations",
              r"\textbf{Collateralized debt obligations (CDOs)} & Fixed-income securities backed by diversified \textcolor{red}{debt obligations}"),
        (144, "Collateralized loan obligations (CLOs) & Fixed-income securities backed by diversified floating-rate leveraged loans",
              r"\textbf{Collateralized loan obligations (CLOs)} & Fixed-income securities backed by diversified \textcolor{red}{floating-rate leveraged loans}"),
        (144, "Tailored debt-exposure profiles", r"Tailored \textcolor{blue}{debt-exposure profiles}"),
        (144, "Tailored loan and interest-rate exposure profiles", r"Tailored \textcolor{blue}{loan and interest-rate exposure profiles}"),
        (144, "Mortgage-backed securities (MBS) & Bonds backed by commercial or residential mortgage loans",
              r"\textbf{Mortgage-backed securities (MBS)} & Bonds backed by \textcolor{red}{commercial or residential mortgage loans}"),
        (144, "Asset-backed securities (ABS) & Bonds backed by credit-card, auto, and other loans",
              r"\textbf{Asset-backed securities (ABS)} & Bonds backed by \textcolor{red}{credit-card, auto, and other loans}"),
        (144, "Covered bonds & Senior debt backed by commercial/residential mortgages or public-sector assets",
              r"\textbf{Covered bonds} & Senior debt backed by \textcolor{red}{commercial/residential mortgages or public-sector assets}"),
        (144, "Exposure to real estate and prepayment/extension volatility",
              r"\textcolor{blue}{Exposure to real estate and prepayment/extension volatility}"),
        (144, "Exposure to consumer loans and volatility",
              r"\textcolor{blue}{Exposure to consumer loans and volatility}"),
        # p149: the source colors the defining phrases in each risk method.
        (149, r"Method & Description & Advantage & Disadvantage\\\hline",
              r"\textbf{Method} & \textbf{Description} & \textbf{Advantage} & \textbf{Disadvantage}\\\hline"),
        (149, "Parametric & Uses expected value and standard deviation of risk factors under a normal-distribution assumption & Simple and transparent & Poor for non-normal returns or option-based portfolios",
              r"\textbf{Parametric} & Uses \textcolor{red}{expected value and standard deviation} of risk factors under a \textcolor{red}{normal-distribution assumption} & Simple and transparent & Poor for \textcolor{red}{non-normal returns or option-based portfolios}"),
        (149, "Historical simulation & Prices the portfolio using historical parameters and ranks outcomes & Actual results; accommodates options without an assumed probability distribution & Depends strongly on historical period and repeated market patterns",
              r"\textbf{Historical simulation} & Prices the portfolio using \textcolor{red}{historical parameters} and \textcolor{red}{ranks outcomes} & Actual results; \textcolor{red}{accommodates options without an assumed probability distribution} & Depends strongly on historical period and repeated market patterns"),
        (149, "Monte Carlo & Generates random outcomes from portfolio measures and sensitivities & Probability-distribution scenarios; accommodates options & Depends heavily on model assumptions; less transparent",
              r"\textbf{Monte Carlo} & \textcolor{red}{Generates random outcomes} from portfolio measures and sensitivities & Probability-distribution scenarios; \textcolor{red}{accommodates options} & Depends heavily on \textcolor{red}{model assumptions}; less transparent"),
        (149, "Hypothetical scenario analysis can supplement these methods",
              r"\textbf{Hypothetical scenario analysis} can \textcolor{red}{supplement these methods}"),
        # p156--157: example headings are orange heavy type in the slides.
        (156, r"{\small\noindent Example: short-term alpha trade\par}",
              r"{\small\noindent \textcolor{orange!85!yellow}{\textbf{Example: short-term alpha trade}}\par}"),
        (156, r"{\small\noindent Example: long-term alpha trade\par}",
              r"{\small\noindent \textcolor{orange!85!yellow}{\textbf{Example: long-term alpha trade}}\par}"),
        (157, r"{\small\noindent Example: risk rebalance\par}",
              r"{\small\noindent \textcolor{orange!85!yellow}{\textbf{Example: risk rebalance}}\par}"),
        (157, r"{\small\noindent Example: cash flow driven (client redemption)\par}",
              r"{\small\noindent \textcolor{orange!85!yellow}{\textbf{Example: cash flow driven (client redemption)}}\par}"),
        (157, r"{\small\noindent Example: cash flow driven (new trade mandate)\par}",
              r"{\small\noindent \textcolor{orange!85!yellow}{\textbf{Example: cash flow driven (new trade mandate)}}\par}"),
    ]
    for change in changes:
        content = on_page(content, *change)
    content = content.replace(r"\begin{document}", MARKER + "\n" + r"\begin{document}", 1)
    TARGET.write_text(content, encoding="utf-8")
    print(f"Styled {len(changes)} late Pathway screenshot passages")


if __name__ == "__main__":
    main()
