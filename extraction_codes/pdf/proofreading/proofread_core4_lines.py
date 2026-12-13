"""Page-scoped, idempotent visual corrections to the Core 4 PDF extraction.

Each replacement below was checked against the corresponding embedded source
image and its position on the original PDF page. Run after fix_core4_fx.py.
"""

from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[3]
DEST = ROOT / 'extracted_files/Core 4 Derivatives and Risk Management 笔记.tex'
s = DEST.read_text(encoding='utf-8')
MARKER = r'\medskip\noindent\textit{Embedded material from the original page:}\par'


def page_range(page):
    begin = s.index(r'\section*{Original page ' + str(page) + '}')
    end = s.find(r'\clearpage', begin)
    return begin, len(s) if end < 0 else end


def literal(page, old, new):
    global s
    begin, end = page_range(page)
    section = s[begin:end]
    if new and new in section:
        pass
    elif old in section:
        assert section.count(old) >= 1, (page, old[:60])
        section = section.replace(old, new)
    else:
        assert not new or new in section, (page, old[:60])
    s = s[:begin] + section + s[end:]


def ocr(page, occurrence, body):
    """Replace one text-only image transcript, preserving its source marker."""
    global s
    begin, end = page_range(page)
    section = s[begin:end]
    positions = [m.start() for m in re.finditer(re.escape(MARKER), section)]
    assert len(positions) > occurrence, (page, occurrence, len(positions))
    start = positions[occurrence] + len(MARKER)
    tail = section[start:]
    finish = re.search(r'(?=\n(?:\\noindent\\hspace\*|\\medskip\\noindent\\textit\{|\\subsection\*|\\end\{document\}))', tail)
    stop = start + (finish.start() if finish else len(tail))
    replacement = '\n' + body.strip() + '\n'
    section = section[:start] + replacement + section[stop:].lstrip('\n')
    s = s[:begin] + section + s[end:]


def between(page, start_anchor, end_anchor, body):
    global s
    begin, end = page_range(page)
    section = s[begin:end]
    if start_anchor not in section:
        assert body.strip() in section, (page, start_anchor)
        return
    start = section.index(start_anchor)
    stop = section.index(end_anchor, start)
    section = section[:start] + body.strip() + '\n' + section[stop:]
    s = s[:begin] + section + s[end:]


# Page 17: the image letters and terminal punctuation are visibly legible.
literal(17, '52 shares of the stock\\par}', '52 shares of the stock.\\par}')
literal(17, 'BY buys Insurance', 'BY buys insurance')
literal(17, 'overal portfolio', 'overall portfolio')

# Page 19: an earlier table replacement swallowed eight native PDF text lines.
literal(19,
    r'\medskip\noindent\textit{Embedded material from the original page:}\par' + '\n' +
    r'\[\sigma_{\rm annual}=\sigma_{\rm month}\sqrt{\frac{252}{21}}.\]',
    '\n'.join([
        r'\noindent\hspace*{0.0mm}Implied Volatility and Volatility Skew隐含波动率和波动率偏斜\par',
        r'\noindent\hspace*{2.0mm}Realized Volatility and Implied Volatility\par',
        r'\noindent\hspace*{4.5mm}Realized volatility (i.e., historical volatility) is the square root of the realized variance of\par',
        r'\noindent\hspace*{4.5mm}returns, and measures the range of past price outcomes for the underlying asset 实际波\par',
        r'\noindent\hspace*{4.5mm}动率(即历史波动率)是实际收益方差的平方根,用于衡量标的资产过去价格变动的\par',
        r'\noindent\hspace*{4.5mm}范围\par',
        r'\noindent\hspace*{4.5mm}Assumption of Square Root Rule: returns should be independent and identically\par',
        r'\noindent\hspace*{4.5mm}distributed (i.i.d.) 平方根法则假设:收益率应独立且同分布\par',
        MARKER,
        r'\[\sigma_{\rm annual}=\sigma_{\rm month}\sqrt{\frac{252}{21}}.\]',
    ]))
literal(19,
    r"For every \$1 increase up to the higher strike price, the spread's exercise value rises by \$1.",
    r'For every unit increase up to the higher strike price, the exercise value of this spread increases by 1.0.')

# Pages 25--27: remove checkbox artifacts and restore the source calculations.
literal(25, r'{\small\noindent 囗\par}' + '\n', '')
ocr(26, 0, r'''
\noindent Example: BM entered a long 6\(\times\)9 FRA with a notional amount of \$10 million. The six-month spot rate is 0.628\%; the nine-month spot rate is 0.712\%. After 90 days, the three-month rate is 1.25\% and the six-month rate is 1.35\%.
\begin{align*}
\text{Original FRA rate:}\quad &[1+0.628\%(180/360)][1+f(90/360)]
  =1+0.712\%(270/360),\quad f=0.88\%,\\
\text{New forward rate:}\quad &[1+1.25\%(90/360)][1+f_{90}(90/360)]
  =1+1.35\%(180/360),\quad f_{90}=1.45\%,\\
V_{T=90}&=\frac{\$10{,}000{,}000(1.45\%-0.88\%)(90/360)}{1+1.35\%(180/360)}=\$14{,}154.
\end{align*}
''')
ocr(27, 0, r'''
\noindent Example: BY expects the three-month reference rate to fall from 3\% to 2.4\%. For a \$150 million three-month deposit, how many Eurodollar futures contracts lock in the 3\% return?
\begin{align*}
\text{Interest at 3\%}&=3\%\times\$150\text{ million}\times(3/12)=\$1.125\text{ million},\\
\text{Interest at 2.4\%}&=2.4\%\times\$150\text{ million}\times(3/12)=\$0.9\text{ million},\\
\text{Required hedge profit}&=\$1.125\text{ million}-\$0.9\text{ million}=\$0.225\text{ million},\\
N&=\frac{\$225{,}000}{60\text{ bps}\times\$25}=150\text{ contracts}.
\end{align*}
BY takes a long position in Eurodollar futures to gain from the increase in contract price.
''')

# Page 29--30: restore subscripts and operators from the five source images.
ocr(29, 0, r'''
\begin{align*}
\mathrm{BPV}_{\rm bond}&=\mathrm{MDUR}_{\rm bond}(\%)\times\mathrm{MV}_{\rm bond}\times0.01
 =\mathrm{MDUR}_{\rm bond}\times\mathrm{MV}_{\rm bond}\times0.01\%,\\
\mathrm{BPV}_{\rm CTD}&=\mathrm{MDUR}_{\rm CTD}\times\mathrm{MV}_{\rm CTD}\times0.01\%\\
&=\mathrm{MDUR}_{\rm CTD}\times(\text{CTD quoted price}/100)\times\text{contract size}\times0.01\%.
\end{align*}
\noindent 王牌陈的友情提示：PVBP、DV01。\par
''')
ocr(30, 1, r'''
\begin{align*}
\mathrm{BPV}_p&=8\times79{,}888{,}560\times0.01\%=\$63{,}910.848,\\
\mathrm{BPV}_{\rm CTD}&=7.38\times\frac{128.5+0.5}{100}\times100{,}000\times0.01\%=\$95.202,\\
\mathrm{BPVHR}&=-\frac{63{,}910.848}{95.202}\times1.03=-691.458.
\end{align*}
Therefore, BM should short 691 futures contracts to fully hedge the portfolio.
''')
ocr(30, 2, r'''
\begin{align*}
\mathrm{BPV}_p+\mathrm{BPVHR}\times\mathrm{BPV}_F&=\mathrm{BPV}_T,\\
\mathrm{BPVHR}&=\frac{\mathrm{BPV}_T-\mathrm{BPV}_p}{\mathrm{BPV}_F}
=\frac{\mathrm{BPV}_T-\mathrm{BPV}_p}{\mathrm{BPV}_{\rm CTD}}\times\mathrm{CF}.
\end{align*}
''')
ocr(30, 3, r'''
\begin{align*}
\mathrm{BPVHR}&=\frac{\mathrm{MDUR}_T-\mathrm{MDUR}_p}{\mathrm{MDUR}_F}\times\frac{\mathrm{MV}_p}{P_F},\\
\mathrm{BPV}_F&=\mathrm{MDUR}_F P_F\times0.01\%,\\
\mathrm{BPV}_p&=\mathrm{MDUR}_p\mathrm{MV}_p\times0.01\%,\\
\mathrm{BPV}_T&=\mathrm{MDUR}_T\mathrm{MV}_p\times0.01\%.
\end{align*}
''')

# Page 31: preserve the four numbered notes in their original reading order.
ocr(31, 1, r'''
\noindent 投资者参与右图权益互换的逻辑是什么？\par
\begin{enumerate}
\item 认为未来股票的回报会超过5\%。
\item 借钱买股票：融资成本5\%，获取股票收益。
\item 低成本地改变资产配置，如持有债券多，想换股票。
\item 对手方持有股票，具有投票权与分红权。
\end{enumerate}
\noindent 互换现金流示意：支付5\%，收取股票收益。\par
''')

# Page 32: a closing parenthesis was lost by OCR.
literal(32, r'2-(-0.29\%]×', r'2-(-0.29\%)]×')

# Page 34: zero was recognized as the letter O.
literal(34, 'Nf<O,short position', 'Nf<0,short position')

# Pages 35--36: correct the example equations and several words OCR misread.
literal(35, 'the vaue of the portfolio', 'the value of the portfolio')
literal(35, r'{\small\noindent 口\par}' + '\n', '')
ocr(35, 1, r'''
\noindent Example 1. To reduce European stocks by 3.4\% of €106,000,000 (€3,604,000), BM sells EURO STOXX 50 futures:
\[N_f=\frac{\beta_T-\beta_S}{\beta_f}\frac{S}{F}
=\frac{0-1.2}{1}\frac{3{,}604{,}000}{3{,}500\times10}=-123.57.\]
BM sells 124 futures contracts. To add €3,604,000 of German bond exposure:
\begin{align*}
\mathrm{BPV}_T&=9.5\times0.01\%\times€3{,}604{,}000=€3{,}424,\\
\mathrm{BPV}_{\rm CTD}&=8.623\times0.01\%\times[(98.14/100)\times€100{,}000]=€84.63,\\
\mathrm{BPVHR}&=\frac{\mathrm{BPV}_T-\mathrm{BPV}_p}{\mathrm{BPV}_{\rm CTD}}\times\mathrm{CF}
=\frac{3{,}424-0}{84.63}\times0.6195=25.06.
\end{align*}
BM buys 25 Euro-Bund futures contracts.
''')
ocr(35, 2, r'''
\noindent Example 2. BY holds \$50 million of large-cap domestic equity and wants to move \$20 million from large-cap to mid-cap stocks. Large-cap stocks have average beta 1.03, and the desired beta of mid-cap stocks is 1.20. A large-cap futures contract has price \$263,750 and beta 0.98; a mid-cap futures contract has price \$216,500 and beta 1.14.
\noindent To convert the large-cap stock to cash and then the cash to mid-cap stock, the required numbers of futures contracts are:
\begin{align*}
N_{L,f}&=\frac{0-1.03}{0.98}\frac{20{,}000{,}000}{263{,}750}=-79.7,\\
N_{M,f}&=\frac{1.20-0}{1.14}\frac{20{,}000{,}000}{216{,}500}=97.24.
\end{align*}
BY sells 80 large-cap futures contracts and buys 97 mid-cap futures contracts.
''')
ocr(36, 0, r'''
\noindent Example 3. BS will receive \$10 million in three months and believes the market outlook over that period is highly attractive. She wants to invest now: \$6 million in stocks with average beta 1.08 and \$4 million in bonds with modified duration 5.25. A stock index futures contract sells at \$210,500 and has beta 0.97. A bond futures contract sells for \$115,750 and has modified duration 6.05. The required numbers of stock index and bond futures positions are:
\begin{align*}
N_{\rm equity\ future}&=\frac{1.08-0}{0.97}\frac{6{,}000{,}000}{210{,}500}=31.74,\\
N_{\rm bond\ future}&=\frac{5.25-0}{6.05}\frac{4{,}000{,}000}{115{,}750}=29.99.
\end{align*}
BS buys 32 stock index futures contracts and 30 bond futures contracts.
''')
ocr(36, 1, r'''
\noindent BJ knows these changes would entail considerable trading in stocks and bonds, so BJ decides to execute a series of swaps. These would change its position temporarily, more easily and less expensively than physical transactions. BJ increases large-cap exposure through the S\&P 500 Index and small-cap exposure through the S\&P SmallCap 600 Index (SPSC). BJ replicates the Bloomberg Barclays US Treasury Index (BBT) for government bonds and the BofA Merrill Lynch US Corporate Index (BAMLC) for corporate bonds.
''')

# Page 37: the OCR confused BJ with B] and lost two list numbers.
literal(37, 'B] uses', 'BJ uses')
literal(37, 'B] receives', 'BJ receives')
literal(37, 'B] pays', 'BJ pays')
literal(37, 'B] could', 'BJ could')
between(37, r'{\small\noindent Example\par}',
        r'\noindent\hspace*{0.0mm}Market Expectations', r'''
\noindent Example. BJ uses equity and fixed-income swaps to achieve its target allocation. Payments occur on the same dates six months apart, and the slide says BS decides that the swaps mature in one year.
\begin{enumerate}
\item Equity swap 1: BJ receives the total return of the S\&P 500 and pays the market reference rate (MRR) minus an agreed spread, both on \$27 million notional.
\item Equity swap 1: BJ receives the total return of the SPSC and pays the MRR minus an agreed spread, both on \$3 million notional.
\item Fixed-income swap 1: BJ pays the total return of the BBT and receives the MRR minus an agreed spread, both on \$25 million notional.
\item Fixed-income swap 2: BJ pays the total return of the BAMLC and receives the MRR minus an agreed spread, both on \$5 million notional.
\end{enumerate}
\noindent BJ could face a cash-flow problem if fixed-income payments exceed equity receipts and the portfolio does not generate enough cash to fund the net obligation. The stock and bond portfolio will generate cash only from dividends and interest.
''')

# Page 39: a source slide number was captured as body text.
literal(39, r'{\small\noindent 10\par}' + '\n', '')

# Page 43: the four-column image was read down columns rather than across rows.
ocr(43, 0, r'''
\begin{center}\small
\begin{tabular}{p{.23\linewidth}p{.32\linewidth}p{.32\linewidth}}
\hline
 & 剧烈下跌（波动率加大） & 保持稳定（波动率减小）\\\hline
Volatility futures & Long futures & Short futures\\
Volatility options & Long call option; short put option & Long put option; short call option\\
Variance swaps & 收 realized 市场方差；付 strike 约定的方差 & 收 strike 约定的方差；付 realized 市场的方差\\\hline
\end{tabular}
\end{center}
''')

# Page 44: OCR flattened every square into a trailing digit.
ocr(44, 1, r'''
\noindent Example. BY sells \$50,000 Vega notional of a one-year variance swap on the S\&P 500 at a strike of 20\% (annual volatility). Six months later, the S\&P 500 has annualized realized volatility of 16\%, and the fair strike of a new six-month variance swap is 19\%. If the annual interest rate is 2.5\%, what is the current value of BY's short position?
\begin{align*}
V_{t,\rm short}&=\frac{50{,}000}{2\times20}\left[20^2-\left(\frac{6}{12}16^2+\frac{6}{12}19^2\right)\right]
\frac{1}{1+2.5\%(6/12)}=\$112{,}963,\\
\mathrm{Settlement}_{T,\rm short}&=\frac{50{,}000}{2\times20}(20^2-18^2)=\$95{,}000.
\end{align*}
If the one-year realized volatility at expiration is 18\%, the settlement amount is \$95,000. BY receives this amount from the swap buyer.
''')

# Page 50: reconstruct the answer options obscured by overlapping annotations.
ocr(50, 0, r'''
\noindent Example. A UK manager (BM) has an unhedged foreign-currency asset exposure denominated in the South African rand (ZAR). Assuming all ZAR/GBP options have the same notional amount and maturity, which long hedge is most expensive?
\begin{enumerate}
\item[A.] ATM GBP call.
\item[B.] 25-delta GBP call.
\item[C.] GBP put with strike equal to the current spot rate.
\end{enumerate}
\noindent 批注：本币为 GBP，外币为 ZAR。BM 担心 ZAR 贬值、GBP 升值，即 ZAR/GBP 上升，因此应该买入 GBP 看涨期权。ATM 为 50-delta，delta 为 0.5，比 25-delta 的价外看涨期权更贵。
''')

# Page 47: retain each line of the slide and the annotations around the table.
ocr(47, 0, r'''
\noindent Example:\par
\noindent A Hong Kong BM has a European stock, which was valued €8,000,000 one year ago. 批注：港币是本币，欧元是外币。\par
\noindent BM used a FX forwards contract to manage the foreign-currency risk: she has a short position of €8,000,000 on a HKD/EUR forward contract. 批注：直接报价法；担心汇率下降，即 short 头寸。\par
\noindent The contract is coming due soon, but BM doesn't want to sell the stock right now. So, she wants to use FX swaps to roll the hedges forward three months.\par
\noindent The market value of the EUR denominated stock has increased (measured in EUR), and BM expects the HKD/EUR FX rate to decrease. 批注：长端和短端 forward 的金额可以不一样；大妈有自己的主观判断，欧元贬值，应该 short 更多。\par
\noindent The following spot exchange rates and three-month forward points are in effect when BM transacts the FX swaps necessary to roll the hedges forward:\par
\begin{center}\small
\begin{tabular}{lcc}
\hline
Currency pair & Spot rate & Three-month forward points\\\hline
HKD/EUR & 9.0200--9.0210 & 173--176\\\hline
\end{tabular}
\end{center}
\noindent 批注：T=0。原来是 short forward，卖欧买港。FX swap 是两个 forwards：短端是在当下对冲原有合约，long forward，买欧卖港；长端是三个月以后 short forward（roll 原有的 forward），卖欧买港。\par
''')

# Page 55: retain the left-to-right relationship and tactical-decision note.
ocr(55, 0, r'''
\noindent Strategic decisions along the currency risk spectrum:\par
\[\text{Passive hedging}\longrightarrow\text{Discretionary hedging}
\longrightarrow\text{Active management}\longrightarrow\text{Currency overlay}.\]
\noindent Tactical decisions are associated with active management.\par
''')

# Pages 59--61: restore currency subscripts, Greek symbols, and division.
ocr(59, 2, r'''
\noindent BM uses ten years of monthly CHF/GBP and Swiss Market Index (SMI) data. GBP is the base currency in CHF/GBP, so she inverts it to GBP/CHF for domestic-currency (GBP) return calculations. She computes monthly percentage changes in GBP/CHF and the SMI, then calculates
\[R_{DC}=(1+R_{FC})(1+R_{FX})-1,
\quad R_{FC}=\%\Delta\mathrm{SMI},\quad R_{FX}=\%\Delta S_{\rm GBP/CHF}.\]
To minimize unhedged domestic-currency return variance, she fits
\[R_{DC}=\alpha+\beta(\%\Delta S_{\rm GBP/CHF})+\varepsilon.\]
The estimated regression coefficient is \(\widehat\beta=1.35\).
''')
ocr(60, 0, r'''
\noindent The estimated \(\beta\) is the minimum-variance hedge ratio: it measures the sensitivity of the portfolio's domestic-currency return to percentage changes in the spot rate. The SMI return is highly sensitive to CHF appreciation. BM recommends a hedge ratio of approximately 135\% for Kilmarnock Capital. A long CHF1,000,000 SMI exposure should therefore be hedged with a short CHF position against GBP of approximately CHF1,350,000. Because the professional forward is quoted CHF/GBP, selling CHF means buying base currency GBP, a long CHF/GBP forward position.
''')
literal(61, 'BRL12,000+ 5.5300 BRL/USD = USD2,169.98',
            r'BRL12,000 \(\div\) 5.5300 BRL/USD = USD2,169.98')

# The PDF font maps these common Chinese characters to component-radical code
# points; their displayed glyphs in the source are the ordinary characters.
s = s.translate(str.maketrans({
    '⻛': '风', '⻓': '长', '⻉': '贝', '⻆': '角',
    '⻅': '见', '⺠': '民', '⻢': '马', '⻔': '门',
}))

DEST.write_text(s, encoding='utf-8')
print('Proofread Core 4 lines and embedded OCR against source images')
