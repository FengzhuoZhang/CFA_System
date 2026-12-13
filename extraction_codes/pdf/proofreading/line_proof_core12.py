"""Source-image wording corrections found during the line-by-line PDF review.

Run after proofread_core123_tables.py. Replacements are asserted so a changed
base extraction cannot silently bypass a correction.
"""

from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[3]
FILES = {
    1: ROOT / 'extracted_files' / 'Core 1 Asset Allocation 笔记.tex',
    2: ROOT / 'extracted_files' / 'Core 2 Portfolio Construction 笔记.tex',
}


def replace_once(content: str, old: str, new: str, label: str) -> str:
    if old == new:
        raise AssertionError(f'{label}: original and replacement are identical')
    # A replacement may contain its original text, while a different page may
    # already contain the replacement wording. Count only original occurrences
    # that are not inside a completed replacement.
    completed = [(m.start(), m.end()) for m in re.finditer(re.escape(new), content)]
    pending = [
        m.start() for m in re.finditer(re.escape(old), content)
        if not any(a <= m.start() and m.end() <= b for a, b in completed)
    ]
    if not pending and completed:
        return content
    if len(pending) != 1:
        raise AssertionError(f'{label}: expected one pending occurrence, found {len(pending)}: {old!r}')
    pos = pending[0]
    return content[:pos] + new + content[pos + len(old):]


def replace_image_group(content: str, image_no: int, new_group: str) -> str:
    marker = rf'\paragraph*{{Text from source image {image_no} ('
    start = content.find(marker)
    if start < 0:
        raise AssertionError(f'image {image_no}: marker missing')
    end = content.find(r'\endgroup', start)
    if end < 0:
        raise AssertionError(f'image {image_no}: closing group missing')
    end += len(r'\endgroup')
    old_group = content[start:end]
    if not re.fullmatch(rf'\\paragraph\*\{{Text from source image {image_no} \(page \d+\)\}}[\s\S]*', old_group):
        raise AssertionError(f'image {image_no}: unexpected block')
    return content[:start] + new_group + content[end:]


def fix_core1(content: str) -> str:
    changes = [
        ('Quantitative estimates of the impact of exogenous variables.', 'Quantitative estimates of impact of exogenous variables.', 'image 1'),
        ('Imposes discipline and consistency.', 'Imposes discipline/consistency.', 'image 1'),
        ('Focuses primarily on identifying turning points.', 'Focus primarily on identifying turning points.', 'image 2'),
        ('History is subject to frequent revision; current data may not be reliable.', 'History subject to frequent revision. Current data not reliable.', 'image 2'),
        ('Overfitted in-sample; likely overstates forecast accuracy.', 'Overfitted in-sample. Likely overstates forecast accuracy.', 'image 2'),
        ('Flexible: structural changes can be incorporated easily.', 'Flexible. Structural changes easily incorporated.', 'image 3'),
        ('Items can be added or dropped easily.', 'Items easily added/dropped.', 'image 3'),
        ('Can draw on information from any source.', 'Draw on any information from any source.', 'image 3'),
        ('Manual process limits the depth of analysis.', 'Manual process limits depth of analysis.', 'image 3'),
        ('No consistency of analysis across items or over time.', 'Imposes no consistency of analysis across items or at different points in time.', 'image 3'),
        ('Spending on housing and consumer durables turns up.', 'Upturn in spending on housing and consumer durables.', 'image 7'),
        ('Bond yields may continue to decline but are likely bottoming.', 'Bond yields may continue to decline but likely be bottoming.', 'image 7'),
        ('Unemployment is low, profits are strong, and wages and inflation are rising.', 'Unemployment is low, profits are strong, wages and inflations are rising.', 'image 9'),
        ('Pressure on credit markets.', 'Pressure on credit market.', 'image 9'),
        ('Stock markets rise but are volatile.', 'Stock markets rise but volatile.', 'image 9'),
        ('Rising interest rates, fewer viable investment projects, and accumulated debt.', 'Rising interest rate, fewer viable investment projects, and accumulated debt.', 'image 10'),
        ('Stock market may fall; interest-sensitive and quality stocks perform best.', 'Stock market may fall, with interest-sensitive stocks and “quality” stocks perform best.', 'image 10'),
        ('Typically lasts 12 to 18 months.', 'Typically last 12 to 18 months.', 'image 11'),
        ('Inflation & \\(\\downarrow\\) & Low & \\(\\uparrow\\) & Accelerates & Peaks', 'Inflation & \\(\\downarrow\\) & Low & \\(\\uparrow\\) & Accelerate & Peak', 'image 12'),
        ('Bond yield & Declines but bottoms & Stable or rises slightly', 'Bond yield & Decline but bottoming & Stable or rise slightly', 'image 12'),
        ('Short-term interest-bearing instruments.', 'Meaning short-term interest-bearing instruments.', 'image 13'),
        ('Higher-than-expected inflation raises rental income and property values.', 'Higher-than-expected inflation: rental income will rise and rising property values.', 'image 14'),
        ('Unexpectedly low inflation or deflation puts downward pressure on expected rental income and property values.', 'Unexpectedly low inflation (or deflation) will put downward pressure on expected rental income and property values.', 'image 14'),
        ('Deflation & Preserves purchasing power & Positive for high quality; negative for low quality', 'Deflation & Attractive for keeping purchasing power & Positive for high quality bond. Negative for low quality', 'image 15'),
        ('Inflation above expectation & Positive for short-term investment & Price falls; capital loss & Potential threat if costs cannot be passed on & Faster-rising asset value and lease income', 'Inflation above expectation & Positive for ST investment & Price \\(\\downarrow\\), capital loss & Potential threat if cannot pass cost & Faster rising asset value and lease', 'image 15'),
    ]
    for old, new, label in changes:
        content = replace_once(content, old, new, label)
    content = replace_once(
        content,
        r'\textbf{Monetary and fiscal policy mix: yield-curve shape}\par',
        r'\textbf{The monetary and fiscal policy mix on shape of yield curve}\par',
        'image 17 heading',
    )
    content = replace_once(
        content,
        r'\text{Asset}&r^d-r^f&\Delta\mathrm{Term}&\Delta\mathrm{Credit}&\Delta\mathrm{Equity}&\Delta\mathrm{Liquid}',
        r'E(\%\Delta S_{d/f})&r^d-r^f&\mathrm{Term}^d-\mathrm{Term}^f&\mathrm{Credit}^d-\mathrm{Credit}^f&\mathrm{Equity}^d-\mathrm{Equity}^f&\mathrm{Liquid}^d-\mathrm{Liquid}^f',
        'image 28 header',
    )
    content = replace_once(
        content,
        '\\paragraph*{Equation from source page 25}\n\\[\n\\begin{gathered}',
        '\\paragraph*{Equation from source page 25}\n\\noindent Computed from historical return data. For a portfolio with three assets A, B, and C:\\par\n\\[\n\\begin{gathered}',
        'image 29 introduction',
    )
    content = replace_once(
        content,
        '\\paragraph*{Equation from source page 26}\n\\[\n\\begin{aligned}E(R_A)',
        '\\paragraph*{Equation from source page 26}\n\\noindent For a portfolio with two assets A and B and a three-factor model \\(F_1,F_2,F_3\\):\\par\n\\[\n\\begin{aligned}E(R_A)',
        'image 32 introduction',
    )
    content = replace_once(
        content,
        r'\begin{array}{lccccc}E(\%\Delta S_{d/f})',
        r'\resizebox{\linewidth}{!}{$\begin{array}{lccccc}E(\%\Delta S_{d/f})',
        'image 28 table width',
    )
    content = replace_once(
        content,
        '\\end{array}\n\\]\n\\clearpage\n\\subsection*{Source page 24}',
        '\\end{array}$}\n\\]\n\\clearpage\n\\subsection*{Source page 24}',
        'image 28 table closing',
    )
    return content


def fix_core2(content: str) -> str:
    content = replace_once(
        content,
        '\\text{Effective number of stocks}=\\frac{1}{\\sum_i w_i^2}=\\frac{1}{\\mathrm{HHI}}\n\\]\n',
        '\\text{Effective number of stocks}=\\frac{1}{\\sum_i w_i^2}=\\frac{1}{\\mathrm{HHI}}\n\\]\n\\noindent Here \\(w_i\\) is stock \\(i\\)\'s portfolio weight. When calculating HHI, percentage weights are used as percentages.\\par\n',
        'image 1 notes',
    )
    content = replace_once(
        content,
        r'''\paragraph*{Text from source image 6 (page 17)}
\begingroup\footnotesize\raggedright
\noindent E(R) * coupon income . ;\par
\noindent froting yield\par
\noindent +/- rolldown return\par
\noindent +/- E (Aprice due to investor’s view of benchmark yield)\par
\noindent +/— E (Aprice due to investor’s view of yield spreads)\par
\noindent +/- E (Aprice due to investor’s view of currency value changes)\par
\endgroup''',
        r'''\paragraph*{Text from source image 6 (page 17)}
\begingroup\footnotesize\raggedright
\noindent \(E(R)\approx\) coupon income\\
\(\quad+/-\) rolldown return\\
\(\quad+/-\) \(E(\Delta\text{price due to investor’s view of benchmark yield})\)\\
\(\quad+/-\) \(E(\Delta\text{price due to investor’s view of yield spreads})\)\\
\(\quad+/-\) \(E(\Delta\text{price due to investor’s view of currency value changes})\).\par
\noindent Rolling yield comprises coupon income and rolldown return.\par
\endgroup''',
        'image 6 OCR',
    )
    content = replace_once(
        content,
        'BM manages a British pound-denominated corporate bond portfolio for a US investment firm in London. Inputs for the one-year expected-return calculation are:',
        'BM works for a US investment firm in its London office. She manages the firm’s British pound-denominated corporate bond portfolio. The following exhibit shows information on the portfolio and BM’s expectations for the next year. Expected return for the bond portfolio and its components are on an annualized basis.',
        'image 12 prose',
    )
    content = replace_once(
        content,
        r'''\paragraph*{Text from source image 13 (page 19)}
\begingroup\footnotesize\raggedright
\noindent 1. Coupon income = 2.75 / 97.11 = 2.83\%\par
\medskip
\noindent 2. Rolldown return = (97.27 — 97.11) / 97.11 = 0.16\%\par
\noindent ® Rolling yield=2.83\% + 0.16\% = 2.99\%\par
\medskip
\noindent 3. Expected price change due to views on benchmark yield\par
\noindent = (—3.70 x 0.26\%) + [0.5 x 0.18 x (0.26\%)2] = —0.96\%\par
\medskip
\noindent 4. Expected price change due to views on yield spreads\par
\noindent = [-3.70 x (—0.1\%)] + [0.5 x 0.18 x (—0.1\%)?] = 0.37\%\par
\medskip
\noindent 5. BM expects the British pound, the foreign currency in which her bond position is denominated,\par
\noindent to depreciate by an annualized 50 bps over the investment horizon against the US dollar, the\par
\noindent home country currency. The expected currency loss to the portfolio is thus 0.50\%.\par
\medskip
\noindent M@ E(R) = 2.83\% + 0.16\% — 0.96\% + 0.37\% — 0.5\% = 1.90\% yy\par
\endgroup''',
        r'''\paragraph*{Text from source image 13 (page 19)}
\begingroup\footnotesize\raggedright
\noindent 1. Coupon income = \(2.75/97.11=2.83\%\).\par
\noindent 2. Rolldown return = \((97.27-97.11)/97.11=0.16\%\).\par
\noindent Rolling yield = \(2.83\%+0.16\%=2.99\%\).\par
\noindent 3. Expected price change due to views on benchmark yield:\par
\[(-3.70\times0.26\%)+[0.5\times0.18\times(0.26\%)^2]=-0.96\%.\]
\noindent 4. Expected price change due to views on yield spreads:\par
\[[-3.70\times(-0.1\%)]+[0.5\times0.18\times(-0.1\%)^2]=0.37\%.\]
\noindent 5. BM expects the British pound, the foreign currency in which her bond position is denominated, to depreciate by an annualized 50 bps over the investment horizon against the US dollar, the home country currency. The expected currency loss to the portfolio is thus 0.50\%.\par
\[E(R)=2.83\%+0.16\%-0.96\%+0.37\%-0.5\%=1.90\%.\]
\endgroup''',
        'image 13 calculation',
    )
    content = replace_once(
        content,
        r'D_t&=R D_{t-1}(1+G)\\NAV_t&=NAV_{t-1}(1+G)+C_t-D_t',
        r'D_t&=RD_t\bigl[NAV_{t-1}(1+G)\bigr]\\NAV_t&=NAV_{t-1}(1+G)+C_t-D_t',
        'image 37 distribution formula',
    )
    content = replace_once(content, 'aninvestment portfolio: £1 billion', 'an investment portfolio: £1 billion', 'image 38 space')
    content = replace_once(
        content,
        'An investor could instead commit about \\pounds70 million per year over four years.',
        'An investor can choose to commit a target amount of around \\pounds70 million per year over a period of four years instead of concentrating his or her commitment in a single year.',
        'image 39 closing note',
    )
    content = replace_once(
        content,
        r'\noindent their financial resources in retirement (longevity risk). wo\par',
        r'\noindent their financial resources in retirement (longevity risk).\par',
        'image 47 stray OCR',
    )
    content = replace_once(content, '(8) the cost of providing for the welfare', '(3) the cost of providing for the welfare', 'image 56 list number')
    content = replace_once(content, '[1 + 6\\%(1 — 30\\%)]?°= \\$227,695.46', '\\([1+6\\%(1-30\\%)]^{20}=\\$227,695.46\\)', 'image 69 exponent')
    content = replace_once(content, '100,000x [(1 + 6\\%)?°x (1 — 30\\%) + 30\\% x 1] = \\$254,499.48', '\\(100{,}000[(1+6\\%)^{20}(1-30\\%)+30\\%\\times1]=\\$254,499.48\\)', 'image 71 exponent')
    content = replace_image_group(content, 73, r'''\paragraph*{Text from source image 73 (page 59)}
\begingroup\footnotesize\raggedright
\noindent Example -- deferral taxes (\(B\ne1\)). Max has a current investment with a market value of \$100,000 and cost basis of \$90,000. The stock price grows at 6\% per year for 20 years. The applicable tax rate is 30\%.\par
\noindent \(B=90{,}000/100{,}000=0.9\).\par
\noindent Max's expected wealth at the end of 20 years after the portfolio is sold is\par
\[100{,}000[(1+6\%)^{20}(1-30\%)+30\%\times0.9]=\$251{,}499.48,\]
smaller than the future value if \(B=1\).
\endgroup''')
    content = replace_image_group(content, 74, r'''\paragraph*{Text from source image 74 (page 60)}
\begingroup\footnotesize\raggedright
\[\text{Tax drag (\%)}=\frac{FV_{t=0}-FV_{t\ne0}}{\mathrm{Gain}_{t=0}}.\]
\noindent \(FV_{t=0}\): assuming \(t=0\), calculate future value.\par
\noindent \(FV_{t\ne0}\): assuming \(t\ne0\), apply the correct formula to calculate future value.\par
\noindent \(\mathrm{Gain}_{t=0}\): assuming \(t=0\), calculate the difference between future value and initial investment.\par
\endgroup''')
    content = replace_image_group(content, 75, r'''\paragraph*{Text from source image 75 (page 60)}
\begingroup\footnotesize\raggedright
\noindent Example -- tax drag with accrual taxation. Max has a \$100,000 initial portfolio, expects a 6\% annual return for 20 years, and pays 30\% tax annually on all types of income. What proportion of potential investment gains was consumed by taxes?\par
\noindent Ignoring taxes: \(FV_{t=0}=\$100{,}000(1+6\%)^{20}=\$320{,}713.55\).\par
\noindent Considering taxes: \(FV_{t=0.3}=\$100{,}000[1+6\%(1-30\%)]^{20}=\$227{,}695.46\).\par
\[\text{Tax drag (\%)}=\frac{\$320{,}713.55-\$227{,}695.46}{\$320{,}713.55-\$100{,}000}=\frac{\$93{,}018.09}{\$220{,}713.55}=42.14\%.\]
\noindent Taxes reduced the potential investment gain by approximately 42\%.\par
\endgroup''')
    content = replace_image_group(content, 76, r'''\paragraph*{Text from source image 76 (page 61)}
\begingroup\footnotesize\raggedright
\noindent Max expects a 6\% annual return on a \$100,000 initial portfolio for 20 years. The return is a deferred capital gain, taxed at 30\% when the investment is sold. What proportion of potential investment gains were consumed by taxes?\par
\noindent Ignoring taxes: \(FV=\$100{,}000(1+6\%)^{20}=\$320{,}713.55\).\par
\noindent Considering taxes: \(FV=\$100{,}000[(1+6\%)^{20}(1-30\%)+30\%\times1]=\$254{,}499.48\).\par
\[\text{Tax drag (\%)}=\frac{\$320{,}713.55-\$254{,}499.48}{\$320{,}713.55-\$100{,}000}=\frac{\$66{,}214.07}{\$220{,}713.55}=30\%.\]
\endgroup''')
    content = replace_image_group(content, 80, r'''\paragraph*{Text from source image 80 (page 62)}
\begingroup\footnotesize\raggedright
\noindent Example -- answer.\par
\noindent Q1. Ignoring taxes,\par
\[FV_{t=0,\mathrm{infl}}=\$100{,}000\left[\frac{1+6\%(1-0)}{1+2.5\%}\right]^{20}=\$195{,}722.16.\]
\noindent The purchasing power of \$320,713.55 in nominal terms is equivalent to \$195,722.16 in real terms, ignoring taxes.\par
\noindent Q2. With annual taxes,\par
\[FV_{t,\mathrm{infl}}=\$100{,}000\left[\frac{1+6\%(1-30\%)}{1+2.5\%}\right]^{20}=\$138{,}955.93.\]
\noindent Max's expected after-tax, inflation-adjusted wealth at the end of 20 years is \$138,955.93.\par
\noindent Q3. Taxes eroded \$56,766.23 of purchasing power.\par
\endgroup''')
    content = replace_image_group(content, 81, r'''\paragraph*{Text from source image 81 (page 63)}
\begingroup\footnotesize\raggedright
\noindent \textbf{The Impact of Different Sources of Returns with Taxes}\par
\noindent The prior examples demonstrate the basic mechanics of tax calculations in a simplified manner with a single constant return exposed to a single, uniform, unchanging tax rate. In reality, portfolio returns often originate from various sources and may be subject to different tax rates. These rate-of-return and tax-rate issues have implications for portfolio management.\par
\noindent A more comprehensive return model incorporates an annual income component, \(R_{\mathrm{INC}}\), taxed yearly at the tax rate \(t_X\), and capital appreciation, \(R_{\mathrm{CAPITAL}}\), taxed upon liquidation at the capital gains rate \(t_{\mathrm{CG}}\). Incorporating the after-tax effects on annual returns and the capital gains tax upon investment liquidation on the capital gains portion of an investment's return, we arrive at Equation 7 below as a future value accumulation factor:\par
\[\begin{aligned}
\mathrm{FVIF}_{\mathrm{INC,CAPITAL,TX,TCG}}={}&[1+R_{\mathrm{INC}}(1-t_X)+R_{\mathrm{CAPITAL}}]^T\\
&-\left[\frac{R_{\mathrm{CAPITAL}}}{R_{\mathrm{INC}}(1-t_X)+R_{\mathrm{CAPITAL}}}
\bigl([1+R_{\mathrm{INC}}(1-t_X)+R_{\mathrm{CAPITAL}}]^T-1\bigr)t_{\mathrm{CG}}\right].
\end{aligned}\]
\noindent Equation 7 has two primary elements. The first bracketed term is the future value of the investment after the annual tax on income gains. The second term in brackets has three intermediate terms: the ratio of capital gain return to total after-tax annual return on income and capital gains; the total gain on the investment; and the capital gains tax rate. Multiplying those three terms gives the total capital gains tax, deducted from the investment's future value after annual taxes on income gains.\par
\endgroup''')
    content = replace_image_group(content, 82, r'''\paragraph*{Text from source image 82 (page 63)}
\begingroup\footnotesize\raggedright
\noindent The future value accumulation factor has two parts:\par
\[\begin{aligned}
F={}&\underbrace{[1+R_{\mathrm{INC}}(1-t_X)+R_{\mathrm{CAPITAL}}]^T}_{\text{第1部分：不考虑资本利得税的终值}}\\
&-\underbrace{\left[\frac{R_{\mathrm{CAPITAL}}}{R_{\mathrm{INC}}(1-t_X)+R_{\mathrm{CAPITAL}}}
\bigl([1+R_{\mathrm{INC}}(1-t_X)+R_{\mathrm{CAPITAL}}]^T-1\bigr)t_{\mathrm{CG}}\right]}_{\text{第2部分：卖出时要交的总资本利得税}}.
\end{aligned}\]
\noindent 一句话概括公式含义：税后终值 = 每年扣完收入税后的资产终值 − 最后卖出要交的资本利得税总额。\par
\endgroup''')
    content = replace_image_group(content, 83, r'''\paragraph*{Text from source image 83 (page 63)}
\begingroup\footnotesize\raggedright
\noindent Capital gains tax has three factors:\par
\noindent 小项1：\(\dfrac{R_{\mathrm{CAPITAL}}}{R_{\mathrm{INC}}(1-t_X)+R_{\mathrm{CAPITAL}}}\)，资本增值收益占每年全部税后总收益的比例。每赚一块钱总收益里，有多少是资本增值带来的；只有资本增值部分才要交资本利得税，收入部分已经每年交过税了。\par
\noindent 小项2：\([1+R_{\mathrm{INC}}(1-t_X)+R_{\mathrm{CAPITAL}}]^T-1\)，第一部分的终值减去本金。含义：\(T\) 年投资下来，一共赚了多少钱。\par
\noindent 小项3：\(t_{\mathrm{CG}}\)，资本利得税税率。\par
\endgroup''')
    content = replace_image_group(content, 84, r'''\paragraph*{Text from source image 84 (page 64)}
\begingroup\footnotesize\raggedright
\noindent Answer: Ms. Kozlowska's expected wealth is expected to equal EUR319,792.40 after 20 years. Equation 7 is shown above, and the solution discusses its components. As a starting point, the after-tax annual rate of return implied by \(R_{\mathrm{INC}}\) and \(R_{\mathrm{CAPITAL}}\) is 6.6\% per year:\par
\[2\%(1-20\%)+5\%=6.6\%.\]
\noindent Thus, the future value accumulation factor for an investment generating 6.6\% per year for 20 years is 3.5904104. This is the first bracketed term: \([1+2\%(1-20\%)+5\%]^{20}=3.5904104\).\par
\endgroup''')
    content = replace_image_group(content, 85, r'''\paragraph*{Text from source image 85 (page 64)}
\begingroup\footnotesize\raggedright
\noindent Next, compute the capital gains tax using the three components of the second primary element of the equation:\par
\noindent Capital gain return as a share of total after-tax annual return: \(5\%/6.6\%=75.76\%\).\par
\noindent Total gain on the investment: \(2.5904104\).\par
\noindent Capital gains tax rate: \(20\%\).\par
\[\text{Total capital gains tax}=0.7576\times2.59041\times0.20=0.3924864.\]
\[\mathrm{FVIF}_{\mathrm{INC,CAPITAL,TX,TCG}}=3.5904104-0.3924864=3.197924.\]
\noindent Multiplying the result by the initial investment of EUR100,000 gives Ms. Kozlowska's expected after-tax wealth of EUR319,792.40 after 20 years.\par
\endgroup''')
    content = replace_image_group(content, 92, r'''\paragraph*{Text from source image 92 (page 75)}
\begingroup\footnotesize\raggedright
\noindent Example: Frank Smit, CFA, is chief financial officer of Andes Sports Equipment Company (ADSE), a small company based in Amsterdam whose revenues all come from Europe. Demand has been strong, though highly cyclical. ADSE has rising earnings and a strong, low-debt balance sheet. Its defined-benefit pension plan has no retired employees. This active-lives plan has EUR100 million in assets and an EUR8 million surplus relative to the projected benefit obligation (PBO).\par
\noindent The plan's liabilities, all Europe-based, have a duration of 20 years. The discount rate is 6\%. The average age of ADSE's workforce is 39 years.\par
\endgroup''')
    content = replace_image_group(content, 101, r'''\paragraph*{Text from source image 101 (page 82)}
\begingroup\footnotesize\raggedright
\[\mathrm{Spending}_{t+1}=w\,[\mathrm{Spending}_t(1+\mathrm{inflation})]+(1-w)(\mathrm{spending\ rate}\times\mathrm{average\ AUM}).\]
\noindent Here \(w\) is the weight on prior-year spending; AUM means assets under management; inflation is measured by the Higher Education Price Index (HEPI, 高等教育价格指数).\par
\noindent Three spending policies: constant growth rule (\(w=1\)); market value rule (\(w=0\)); hybrid rule (\(0<w<1\)).\par
\endgroup''')
    content = replace_image_group(content, 110, r'''\paragraph*{Text from source image 110 (page 91)}
\begingroup\footnotesize\raggedright
\noindent Example: ABC bank has an equity-to-assets ratio of 10\%. Estimate the percentage change in the market value of equity if liabilities rise by 2\% and assets remain stable.\par
\noindent The financial leverage multiplier is \(M=1/0.1=10\). Thus\par
\[\%\Delta E=(0\%\times10)-(2\%\times9)=-18\%.\]
\endgroup''')
    content = replace_image_group(content, 112, r'''\paragraph*{Text from source image 112 (page 92)}
\begingroup\footnotesize\raggedright
\noindent Example: ABC Corp. has an equity capital ratio \(E/A\) of 10\%. The modified durations of assets and liabilities are 2.3 and 1.6. Liability yields move 75 bps for each 100 bps change in asset yields. Compute the modified duration of equity capital.\par
\[D_E=(2.3\times10)-(1.6\times9\times0.75)=12.2.\]
\endgroup''')
    content = replace_image_group(content, 114, r'''\paragraph*{Text from source image 114 (page 93)}
\begingroup\footnotesize\raggedright
\noindent Example: ABC Corp. has an equity-to-assets ratio of 12.5\%. Annualized asset and liability volatilities are 7\% and 4\%, and their return correlation is 0.3. Calculate the standard deviation of the percentage change in equity capital.\par
\[\sigma_{\Delta E/E}^{2}=64(0.0049)+49(0.0016)-2(8)(7)(0.07)(0.04)(0.3)=0.298.\]
\[\sigma_{\Delta E/E}=0.546.\]
\endgroup''')
    content = replace_image_group(content, 120, r'''\paragraph*{Text from source image 120 (page 101)}
\begingroup\footnotesize\raggedright
\[\text{Effective-spread transaction cost estimate}=
\text{trade size}\times
\begin{cases}
\text{trade price}-(\text{bid}+\text{ask})/2,&\text{buy order},\\
(\text{bid}+\text{ask})/2-\text{trade price},&\text{sell order}.
\end{cases}\]
\noindent Note: effective spread and transaction cost estimated using effective spread are different concepts.\par
\endgroup''')
    content = replace_image_group(content, 122, r'''\paragraph*{Text from source image 122 (page 103)}
\begingroup\footnotesize\raggedright
\noindent Example: BM decides to buy 1,000 JinSan shares at \$20. The price reaches \$20.05 when she calls her broker. She buys 800 shares at \$20.06, pays \$18 commission, and leaves 200 shares unfilled. The closing price is \$20.09.\par
\noindent Paper portfolio gain: \((\$20.09-\$20)\times1{,}000=\$90\). Actual portfolio gain: \((\$20.09-\$20.06)\times800-\$18=\$6\).\par
\noindent Implementation shortfall: \(\$90-\$6=\$84\). Components: commission \$18; delay \((\$20.05-\$20)\times800=\$40\); market impact \((\$20.06-\$20.05)\times800=\$8\); missed trade opportunity \((\$20.09-\$20)\times200=\$18\).\par
\endgroup''')
    content = replace_once(content, 'lvy University', 'Ivy University', 'image 102 university name') if content.count('lvy University') == 1 else content.replace('lvy University', 'Ivy University')
    content = content.replace('chief investment officer(ClO)', 'chief investment officer (CIO)')
    content = content.replace('the ClO and board', 'the CIO and board')
    content = replace_once(content, '\\textbf{P(loss)}', '\\textbf{P(purchasing power impairment)}', 'image 34 header')
    content = replace_once(
        content,
        '\\paragraph*{Text from source image 91 (page 74)}',
        '\\noindent 图中批注：从养老金本身角度，更高的资金覆盖率可以承受未来潜在损失，即使发生损失，计划仍可能足额供资。从公司角度，较低的债务比率和较高的盈利能力意味着基金遭受损失时，发起人有更强能力增加缴款。\\par\n\\paragraph*{Text from source image 91 (page 74)}',
        'image 90 annotations',
    )
    content = replace_once(
        content,
        '\\clearpage\n\\subsection*{Source page 75}',
        '\\noindent 图中批注：当养老金资产亏损时，发起人的经营收入也可能很差，限制其增加缴款的能力。提前退休或一次性支取条款会缩短负债久期，也可从流动性角度解释。较年轻且在职人员比例较高的计划，负债久期更长。\\par\n\\clearpage\n\\subsection*{Source page 75}',
        'image 91 annotations',
    )
    content = re.sub(r'(?m)^(\\noindent )(?:(?:®@|®|@|©|°|\*|O)\s*[—-]?\s+)', r'\1\\textbullet\\ ', content)
    return content


def main() -> None:
    for core, fn in ((1, fix_core1), (2, fix_core2)):
        path = FILES[core]
        old = path.read_text(encoding='utf-8')
        new = fn(old)
        if new != old:
            path.write_text(new, encoding='utf-8')
        print(f'core{core}: {"updated" if new != old else "no changes"}')


if __name__ == '__main__':
    main()
