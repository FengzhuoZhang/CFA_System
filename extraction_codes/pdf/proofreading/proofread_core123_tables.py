"""Replace cross-column OCR of selected CFA PDF tables with checked LaTeX."""

from pathlib import Path
import re
import sys
from itertools import zip_longest

ROOT = Path(__file__).resolve().parents[3] / 'extracted_files'


def table(headers, rows, widths=None, title=None, size='footnotesize'):
    n = len(headers)
    if widths is None:
        widths = [0.90/n] * n
    assert len(widths) == n and sum(widths) <= 0.92
    cols = '|'.join(r'>{\raggedright\arraybackslash}p{' + f'{w:.3f}' + r'\linewidth}' for w in widths)
    out = ['\\begingroup\\' + size,
           r'\setlength{\tabcolsep}{' + ('1pt' if n >= 6 else '3pt') + '}']
    if title:
        out.append(r'\textbf{' + title + r'}\par')
    out += [r'\begin{longtable}{|' + cols + '|}', r'\hline',
            ' & '.join(r'\textbf{' + h + '}' for h in headers) + r'\tabularnewline\hline']
    for row in rows:
        assert len(row) == n
        out.append(' & '.join(row) + r'\tabularnewline\hline')
    out += [r'\end{longtable}', r'\endgroup']
    return '\n'.join(out)


def bullet_table(title, left_header, right_header, left, right):
    rows = []
    for a, b in zip_longest(left, right, fillvalue=''):
        rows.append([r'\textbullet\ ' + a if a else '', r'\textbullet\ ' + b if b else ''])
    return table([left_header, right_header], rows, [0.45,0.45], title)


def replace_block(s, image_number, page, body):
    pat = re.compile(
        r'\\paragraph\*\{Text from source image ' + str(image_number) +
        r' \(page ' + str(page) + r'\)\}\s*\\begingroup\\footnotesize\\raggedright\s*.*?\\endgroup',
        re.S,
    )
    replacement = r'\paragraph*{Text from source image ' + str(image_number) + ' (page ' + str(page) + ')}' + '\n' + body
    result, n = pat.subn(lambda _: replacement, s)
    if n == 0 and r'\paragraph*{Text from source image ' + str(image_number) + ' (page ' + str(page) + ')}' in s:
        return s  # Already proofread in an earlier pass.
    if n != 1:
        raise RuntimeError(f'Expected one block for image {image_number}, page {page}; found {n}')
    return result


def core1():
    path = ROOT/'Core 1 Asset Allocation 笔记.tex'
    s = path.read_text()
    s = s.replace('\\graphicspath{{./}{processed_files/}}', '\\graphicspath{{./}{extracted_files/}}')
    s = s.replace(r'\usepackage{amsmath,amssymb,graphicx,geometry}',
                  r'\usepackage{amsmath,amssymb,graphicx,geometry,longtable,array}')
    fixes = {
      (1,4): bullet_table('Econometric models approach', 'Strengths', 'Weaknesses',
        ['Can be quite robust, with many factors included.',
         'New data may be collected to quickly generate output.',
         'Quantitative estimates of the impact of exogenous variables.',
         'Imposes discipline and consistency.'],
        ['Complex and time-consuming.', 'Data inputs are not easy to forecast.',
         'Relationships are not static.', 'May give a false sense of precision.',
         'Rarely forecasts turning points well.']),
      (2,5): bullet_table('Leading indicator approach', 'Strengths', 'Weaknesses',
        ['Intuitive and simple.', 'Focuses primarily on identifying turning points.',
         'May be available from third parties and easy to track.'],
        ['History is subject to frequent revision; current data may not be reliable.',
         'Overfitted in-sample; likely overstates forecast accuracy.',
         'Can provide false signals.', 'May provide little more than binary (no/yes) guidance.']),
      (3,6): bullet_table('Checklist approach', 'Strengths', 'Weaknesses',
        ['Limited complexity.', 'Flexible: structural changes can be incorporated easily.',
         'Items can be added or dropped easily.', 'Can draw on information from any source.',
         'Breadth.'],
        ['Subjective, arbitrary, and judgmental.', 'Time-consuming.',
         'Manual process limits the depth of analysis.',
         'No consistency of analysis across items or over time.']),
      (7,8): bullet_table('Phase 1: Initial Recovery', 'Characteristics', 'Capital market effects',
        ['A few months begin at the trough.', 'Business confidence rises.',
         'Stimulative policies are still in place.', 'Negative output gap is large.',
         'Inflation is decelerating.', 'Spending on housing and consumer durables turns up.'],
        ['Short-term rates and government bond yields are low.',
         'Bond yields may continue to decline but are likely bottoming.',
         'Stock markets may rise briskly.',
         'Cyclical assets (small stocks, higher-yield corporate bonds, emerging market equities and bonds) perform well.']),
      (8,8): bullet_table('Phase 2: Early Expansion', 'Characteristics', 'Capital market effects',
        ['Unemployment starts to fall.', 'Output gap remains negative.', 'Profits rise rapidly.',
         'Demand for housing and consumer durables is strong.'],
        ['Central banks withdraw stimulus; short rates move up.',
         'Longer-maturity bond yields are stable or rise slightly.',
         'Yield curve is flattening.', 'Stocks trend upward.']),
      (9,9): bullet_table('Phase 3: Late Expansion', 'Characteristics', 'Capital market effects',
        ['Output gap has closed.', 'Economy is increasingly in danger of overheating.',
         'Unemployment is low, profits are strong, and wages and inflation are rising.',
         'Debt coverage ratios may deteriorate.'],
        ['Interest rates are rising as monetary policy becomes restrictive.',
         'Yield curve continues to flatten.', 'Pressure on credit markets.',
         'Stock markets rise but are volatile.',
         'Cyclical assets underperform and commodities outperform.']),
      (10,9): bullet_table('Phase 4: Slowdown', 'Characteristics', 'Capital market effects',
        ['Economy is slowing and approaching the eventual peak.',
         'Rising interest rates, fewer viable investment projects, and accumulated debt.',
         'Business confidence wavers.', 'Inflation continues to rise.'],
        ['Short-term rates are high.', 'Government bond yields top out and may then decline sharply.',
         'Yield curve may invert.', 'Credit spreads widen.',
         'Stock market may fall; interest-sensitive and quality stocks perform best.']),
      (11,9): bullet_table('Phase 5: Contraction', 'Characteristics', 'Capital market effects',
        ['Typically lasts 12 to 18 months.', 'Profits and production decline sharply.',
         'Central bank eases monetary policy.', 'Tightening credit and bankruptcies.',
         'Unemployment can rise quickly.'],
        ['Short-term rates and bond yields drop.', 'Yield curve steepens substantially.',
         'Stock market declines and then rises.', 'Credit spreads widen.']),
      (12,10): table(['','Initial recovery','Early expansion','Late expansion','Slowdown','Contraction'], [
        ['Inflation', r'\(\downarrow\)', 'Low', r'\(\uparrow\)', 'Accelerates', 'Peaks'],
        ['Economic policy','Stimulative','Less stimulative','Restrictive','Less restrictive','Easing'],
        ['Short-term rate','Low or falling',r'\(\uparrow\)',r'\(\uparrow\)','Peaking',r'\(\downarrow\)'],
        ['Yield curve','Steepens','Flattens','Flattens','Inverts','Steepens'],
        ['Bond yield','Declines but bottoms','Stable or rises slightly',r'\(\uparrow\)','Tops out, then declines',r'\(\downarrow\)'],
        ['Stock price',r'\(\uparrow\)',r'\(\uparrow\)','Peaking and volatile',r'\(\downarrow\)','Rises later in recession'],
      ], [0.16,0.145,0.145,0.145,0.145,0.145], 'Business-cycle summary', 'scriptsize').replace(
          r'\setlength{\tabcolsep}{1pt}', r'\setlength{\tabcolsep}{3pt}', 1) +
        r'\par\noindent Inflation is a lagging indicator; economic policy is countercyclical; stock price is a leading indicator.\par'
        r'\noindent 短期利率与长期利率变化方向基本一致；短期利率反应更敏感，长期利率反应较慢，二者共同影响收益率曲线。',
      (13,11): bullet_table('Inflation and asset classes', 'Cash', 'Bonds',
        ['Short-term interest-bearing instruments.',
         'Relatively attractive in a rising-rate environment.',
         'Deflation may make cash particularly attractive if a zero lower bound binds the nominal interest rate.'],
        ['Rising inflation induces capital losses as the expected-inflation component of yields rises.',
         'Persistent deflation benefits the highest-quality bonds but may impair the creditworthiness of lower-quality debt.']),
      (14,11): bullet_table('Inflation and asset classes', 'Stocks', 'Real estate',
        ['Little effect if inflation remains within the expected cyclical range.',
         'Higher inflation benefits firms able to pass along rising costs.',
         'Deflation is detrimental to asset-intensive, commodity-producing, or highly leveraged firms.'],
        ['Higher-than-expected inflation raises rental income and property values.',
         'Unexpectedly low inflation or deflation puts downward pressure on expected rental income and property values.']),
      (15,11): table(['','Cash','Bond','Equity','Real estate'], [
        ['Inflation within expectation','Neutral','Less price impact','Little effect','Stable asset value'],
        ['Inflation above expectation','Positive for short-term investment','Price falls; capital loss','Potential threat if costs cannot be passed on','Faster-rising asset value and lease income'],
        ['Deflation','Preserves purchasing power','Positive for high quality; negative for low quality','Potential threat','Downward pressure'],
        ['Rising rate','Attractive','Capital loss','',''],
        ['Declining rate','Unattractive','Capital gain','',''],
      ], [0.19,0.17,0.17,0.17,0.17], 'Inflation and asset-class summary', 'scriptsize'),
      (16,12): table(['Monetary policy','Fiscal policy: loose','Fiscal policy: tight'], [
        ['Loose','High real rates + high expected inflation = high nominal rates',
         'Low real rates + high expected inflation = mid-level nominal rates'],
        ['Tight','High real rates + low expected inflation = mid-level nominal rates',
         'Low real rates + low expected inflation = low nominal rates'],
      ], [0.16,0.37,0.37], 'Monetary and fiscal policy mix'),
      (17,13): table(['Cycle phase','Policies','Money-market rates','Yield curve'], [
        ['Initial recovery','Stimulative','Low/bottoming','Steep'],
        ['Early expansion','Withdraw stimulus','Move up','Flatten'],
        ['Late expansion','Become restrictive','Rise','Flatten'],
        ['Slowdown','Tight','Peak','Inverted'],
        ['Contraction','Stimulative','Decline','Steepen'],
      ], [0.24,0.24,0.22,0.20], 'Monetary and fiscal policy mix: yield-curve shape'),
      (18,13): r'''\[
i^*=r_{\mathrm{neutral}}+\pi_e+0.5(\widehat{Y}_e-\widehat{Y}_{\mathrm{trend}})
+0.5(\pi_e-\pi_{\mathrm{target}}).
\]
\(i^*\) is the target nominal policy rate; \(r_{\mathrm{neutral}}\) is the real policy rate at trend growth and target inflation; \(\pi_e\) and \(\pi_{\mathrm{target}}\) are expected and target inflation; \(\widehat{Y}_e\) and \(\widehat{Y}_{\mathrm{trend}}\) are expected and trend real GDP growth rates.''',
      (46,38): table(['Surplus optimization','Hedging/return-seeking portfolios','Integrated asset-liability approach'], [
        ['Simplicity','Simplicity','Increased complexity'],
        ['Linear correlation','Linear or nonlinear correlation','Linear or nonlinear correlation'],
        ['All levels of risk','Conservative level of risk','All levels of risk'],
        ['Any funded ratio','Positive funded ratio for basic approach','Any funded ratio'],
        ['Single period','Single period','Multiple periods'],
      ], [0.30,0.30,0.30], 'Comparing the approaches'),
    }
    for (num,page),body in fixes.items():
        s = replace_block(s, num, page, body)
    path.write_text(s)
    print('Core 1:',len(fixes),'image blocks proofread')


def core2():
    path = ROOT/'Core 2 Portfolio Construction 笔记.tex'
    s = path.read_text()
    s = s.replace('\\graphicspath{{./}{processed_files/}}', '\\graphicspath{{./}{extracted_files/}}')
    s = s.replace(r'\usepackage{amsmath,amssymb,graphicx,geometry}',
                  r'\usepackage{amsmath,amssymb,graphicx,geometry,longtable,array}')
    fixes = {
      (2,13): table(['Approach','Objective','Weights','Risk factors','Turnover'], [
        ['Pure indexing','Closely match benchmark','Same as benchmark','Exactly matched','Similar to benchmark'],
        ['Enhanced indexing','Modest outperformance (20--30 bps); low active risk',
         'Small deviation from benchmark','Primary factors matched, especially duration',
         'Slightly higher than benchmark'],
        ['Active management','Higher outperformance (50 bps or more)',
         'Significant deviation from benchmark','Risk factors deviate','Considerably higher than benchmark'],
      ], [0.16,0.21,0.16,0.20,0.17], 'Fixed-income management approaches', 'scriptsize'),
      (12,19): r'''BM manages a British pound-denominated corporate bond portfolio for a US investment firm in London. Inputs for the one-year expected-return calculation are:''' + '\n' +
        table(['Input','Value'], [
          ['Portfolio notional principal','\pounds100 million'],
          ['Average coupon per \pounds100','\pounds2.75'],
          ['Coupon frequency','Annual'],
          ['Investment horizon','1 year'],
          ['Current average bond price','\pounds97.11'],
          ['Expected average bond price in one year, unchanged yield curve','\pounds97.27'],
          ['Average bond convexity','0.18'],
          ['Average modified duration','3.70'],
          ['Expected benchmark yield change','0.26\%'],
          ['Expected spread change','-0.10\%'],
          ['Expected currency loss from pound depreciation versus US dollar','0.50\%'],
        ], [0.68,0.22], 'Bond portfolio expected-return inputs'),
      (16,22): table(['Liability type','Amount','Timing','Examples','Interest-rate risk measure'], [
        ['Type I','Known','Known','Traditional fixed-income bond with no embedded options',
         'Macaulay duration, modified duration, money duration, or PVBP'],
        ['Type II','Known','Uncertain','Zero-coupon callable and putable bonds; term life insurance policy',
         'Effective duration, using a model for uncertain cash-flow timing and a yield-curve assumption'],
        ['Type III','Uncertain','Known','Floating-rate note; inflation-protected securities',
         'Effective duration, using a model for uncertain cash-flow amounts and a yield-curve assumption'],
        ['Type IV','Uncertain','Uncertain','Property and casualty insurance',
         'Effective duration, using a model for uncertain amount and timing and a yield-curve assumption'],
      ], [0.10,0.10,0.10,0.28,0.32], 'Liability types', 'scriptsize'),
      (25,28): table(['Liquidity','Equity and equity-like','Fixed income and fixed-income-like','Real estate'], [
        ['Marketable/liquid','Public equity; long/short equity; hedge funds',
         'Fixed income; cash','Public real estate; commodities'],
        ['Private/illiquid','Private equity','Private credit','Private real estate; private real assets'],
      ], [0.19,0.24,0.27,0.20], 'Alternative-asset classification'),
      (26,29): table(['Growth','Deflation','Moderate inflation','High inflation'], [
        ['High growth','','Public equity; private equity; high-yield bonds; private credit',
         'Real estate; commodities'],
        ['Low growth or recession','Government bonds','',
         'Inflation-linked bonds; gold'],
      ], [0.20,0.19,0.27,0.24], 'Growth and inflation environments'),
      (27,30): table(['Asset class','Equity','Size','Value','Liq.',
                      'Nominal duration','Inflation','Credit spread','Currency',r'\(R^2\)'], [
        ['Gov bonds','','','','','4.91','','','','0.92'],
        ['Non-US developed','0.88','','','','','','','0.84','0.88'],
        ['High-yield credit','','','','','4.22','','4.76','','0.90'],
        ['Inflation-linked bonds','','','','','6.43','6.88','','','0.86'],
        ['Hedge funds: distress','0.33','0.28','','','','','1.88','','0.92'],
        ['Commodities','','','','','','21.3','','0.99','0.93'],
        ['Public real estate','0.93','','','','4.23','0.97','','','0.67'],
        ['Private real estate','0.22','','','0.12','','2.44','','','0.78'],
      ], [0.17,0.07,0.07,0.07,0.07,0.12,0.09,0.10,0.09,0.05],
         'Asset-class factor sensitivities (Liq. = liquidity)', 'scriptsize'),
      (28,32): table(['Fund type','Subscription','Redemption','Lock-up'], [
        ['Hedge funds','Typically accept capital monthly or quarterly.',
         'Quarterly or annual redemption with 30--90 days notice; may impose a gate; '
         'may hold back 10\% of the redemption amount until the annual audit.',
         'Typically one year in the US, shorter in Europe. Early redemption may incur a penalty, typically 10\%.'],
        ['Private equity, private credit, real estate, and real asset funds',
         'Multiple closes; final close usually one year after the first. Committed capital is called in stages over a three-year investment period.',
         'No redemption provision. Interests may be sold in the secondary market with GP approval. '
         'Distributions are paid as investments are realized; unrealized assets may be distributed in kind at termination.',
         'Typical 10-year life, with GP option to extend one or two years.'],
      ], [0.18,0.24,0.28,0.20], 'Fund subscriptions and redemptions', 'scriptsize'),
      (34,39): table(['Port.','Return','Volatility','99\% VaR','99\% CVaR',
                      '5th pct.','95th pct.','P(real 5\%)','P(loss)'], [
        ['T1','6.22\%','9.23\%','-12.50\%','-15.50\%','1.60\%','10.50\%','37.45\%','8.23\%'],
        ['T2','6.59\%','10.42\%','-14.80\%','-17.60\%','2.00\%','11.40\%','44.56\%','4.43\%'],
        ['T3','7.13\%','11.33\%','-15.90\%','-18.90\%','2.20\%','12.20\%','51.33\%','3.24\%'],
        ['T4','7.44\%','11.65\%','-16.20\%','-19.60\%','2.40\%','12.60\%','56.43\%','2.66\%'],
        ['T5','7.74\%','12.54\%','-17.60\%','-20.80\%','2.40\%','13.20\%','57.89\%','2.99\%'],
        ['T6','7.89\%','13.22\%','-18.80\%','-21.80\%','2.20\%','13.70\%','61.98\%','3.78\%'],
        ['T7','7.92\%','13.56\%','-19.50\%','-22.60\%','2.10\%','14.10\%','62.22\%','4.23\%'],
      ], [0.07,0.10,0.09,0.10,0.10,0.11,0.11,0.11,0.11],
         'Portfolio characteristics at a 10-year horizon (1-year 99\% VaR and CVaR)', 'scriptsize'),
      (39,42): table(['Step','Calculation'], [
        ['Portfolio size in five years',r'\(\pounds1\text{ billion}\times1.06^5\approx\pounds1.338\text{ billion}\)'],
        ['Private-equity NAV in five years',r'\(20\%\times\pounds1.338\text{ billion}=\pounds268\text{ million}\)'],
        ['Commitment today',r'\(\pounds268\text{ million}/1.1\approx\pounds243\text{ million}\)'],
      ], [0.36,0.54], 'Private-equity commitment example', 'scriptsize') +
        r'\par An investor could instead commit about \pounds70 million per year over four years.',
      (40,46): table(['Assets and liabilities','Client A','Client B','Client C'], [
        ['Checking account','5','10','500'],
        ['Savings account','15','100','600'],
        ['Taxable and tax-advantaged investment account','150','1,000','2,500'],
        ['Retirement plan or private pension','40','2,200','450'],
        ['Primary residence and vehicles','0','3,000','800'],
        ['Business assets','0','6,000','30,000'],
        ['Total assets (aggregate worth)','210','12,310','34,850'],
        ['Short-term credit-card debt','10','300','2'],
        ['Education loans (A) or mortgage (B)','310','2,500','0'],
        ['Business liabilities','0','4,500','6,000'],
        ['Total liabilities','320','7,300','6,002'],
      ], [0.48,0.14,0.14,0.14], 'Client balance sheets'),
      (41,46): table(['Measure','Client A','Client B','Client C'], [
        ['Total assets','210','12,310','34,850'],
        ['Total liabilities','320','7,300','6,002'],
        ['Net worth','(110)','5,010','28,848'],
        ['Savings account','15','100','600'],
        ['Taxable and tax-advantaged investment account','150','1,000','2,500'],
        ['Short-term credit-card debt','10','300','2'],
        ['Investable net worth','155','800','3,098'],
        ['Business assets','0','6,000','30,000'],
        ['Business liabilities','0','4,500','6,000'],
        ['Investable net worth after business sale','155','2,300','27,098'],
      ], [0.48,0.14,0.14,0.14], 'Investable net worth'),
      (43,48): table(['Characteristic','Institution','Individual'], [
        ['Purpose','Specific','Multiple'],['Objectives','Static','Dynamic'],
        ['Number of liabilities','Many','A handful'],
        ['Relative size of individual liabilities','Small','Variable'],
        ['Time horizon','Long-term or infinite','Multiple'],
        ['Asset size','Very large','Usually small'],
      ], [0.34,0.28,0.28], 'Institutional and individual investors'),
      (44,48): table(['Characteristic','Institution','Individual'], [
        ['Risk','Objective and quantifiable','Failure to meet specific goals'],
        ['Performance measurement','Index or benchmark','Shortfall relative to goal'],
        ['Investment options','More access','Less access'],
        ['Tax situation','Often tax-exempt','Taxable and complex'],
        ['Sophistication','High','Low to average'],
        ['Customization','Low to medium','High'],
      ], [0.34,0.28,0.28], 'Institutional and individual investors (continued)'),
      (45,48): table(['Feature','Developed markets','Emerging markets'], [
        ['Markets','Large, active markets; diverse investment alternatives',
         'Smaller markets; limited investment alternatives'],
        ['Access to information','High','Low'],
        ['Regulation','Regulated market practices','Less-regulated market practices'],
      ], [0.24,0.33,0.33], 'Developed and emerging markets'),
      (49,50): r'''John plans to retire in three years. His wage is \$50,000, growing 2\% annually. The nominal risk-free rate is 4\%, and the occupational-income risk premium is 3\%, giving a 7\% discount rate.''' + '\n' +
        table(['Year','Wages','Present value','Survival probability','Probability-weighted wages'], [
          ['1','\$51,000','\$47,664','99\%','\$47,187'],
          ['2','\$52,020','\$45,436','98\%','\$44,527'],
          ['3','\$53,060','\$43,313','98\%','\$42,447'],
          ['Total human capital','','','','\$134,161'],
        ], [0.10,0.17,0.17,0.22,0.24], 'Present value of human capital'),
      (50,50): table(['Assets','Liabilities'], [
        ['Financial assets; real assets; personal property',
         'Short-term debt (credit cards, taxes); long-term debt (house, education)'],
        ['Traditional balance sheet: net worth = assets minus liabilities',''],
        ['Human capital','Present value of future consumption; bequests'],
        ['Economic balance sheet: surplus/economic net worth = net worth + human capital - consumption - bequests',''],
      ], [0.45,0.45], 'Traditional and economic balance sheets'),
      (58,55): r'''Cheung, age 32, is single and in excellent health. Her salary covers all expenses and allows contributions to retirement and taxable savings accounts. Her balance sheet at year-end is:''' + '\n' +
        table(['Asset','Amount','Liability or net worth','Amount'], [
          ['Cash','\$5,000','Mortgage on residence','\$400,000'],
          ['Taxable investments','\$25,000','',''],
          ['Tax-deferred investments','\$50,000','',''],
          ['Personal residence','\$450,000','Net worth','\$130,000'],
          ['Total assets','\$530,000','Total liabilities and net worth','\$530,000'],
        ], [0.26,0.16,0.32,0.16], 'Cheung balance sheet'),
      (61,55): table(['Risk tolerance: low','Risk capacity: high'], [
        ['Describes herself as conservative','Large asset base after inheritance'],
        ['Emotional attachment to stock','Long investment time horizon'],
        ['Little knowledge of investments','More current income than needed'],
        ['Does not want to lose any of the money','No major expenditures anticipated'],
      ], [0.45,0.45], 'Risk-tolerance assessment'),
      (62,56): table(['Investment income','When tax is due','Special provisions may exist'], [
        ['Interest','On receipt or annually (accrual taxation)',
         'Exemptions for specific interest income; favorable rates; exclusions allowing limited interest income to be tax-free.'],
        ['Dividends','On receipt or annually (accrual taxation)',
         'Exemptions, special rates, exclusions, and credits for double taxation.'],
        ['Capital gains','When the asset is sold (deferred taxation)',
         'Capital losses may offset gains; tax may be deferred; long-term gains may receive favorable treatment; lifetime exemptions may apply.'],
      ], [0.18,0.25,0.47], 'Taxation of investment income'),
      (64,57): table(['Taxable income over','Up to','Tax on lower bound','Rate on excess'], [
        ['0','20,000','--','10\%'],
        ['20,000','50,000','2,000','15\%'],
        ['50,000','100,000','6,500','20\%'],
        ['100,000','200,000','16,500','30\%'],
        ['200,000','500,000','46,500','40\%'],
        ['500,000','','166,500','50\%'],
      ], [0.22,0.20,0.25,0.23], 'Tax schedule (dollars)'),
      (86,67): bullet_table('Threshold-based rebalancing policy', 'Advantages', 'Disadvantages',
        ['Reacts to changing market conditions, improving risk management.',
         'More efficient than time-based rebalancing because trades occur only when necessary.',
         'Minimizes transaction costs and tax liabilities.'],
        ['Complex; needs sophisticated monitoring and automation.',
         'Irregular rebalancing frequency: none in stable markets, frequent in volatile markets; may induce short-term focus.',
         'Risk of overreacting to short-term market events and drifting from long-term goals.']),
      (87,70): table(['Investment approach','Description'], [
        ['Norway model','Traditional 60/40 equity/fixed-income allocation, few alternatives, passive management. '
         'Pros: low cost, transparency, scalability, simplicity. Cons: limited value-added potential.'],
        ['Endowment model','High alternatives exposure, active management, outsourcing. '
         'Pros: high value-added potential. Cons: expensive and difficult for most sovereign wealth funds to implement at large scale.'],
        ['Canada model','High alternatives exposure, active management, insourcing. '
         'Pros: high value-added potential and development of internal capabilities. '
         'Cons: potentially expensive and difficult to manage.'],
        ['LDI model','Hedges liabilities and interest-rate risk, including duration-matched fixed-income exposure. '
         'Pros: explicitly recognizes liabilities. Cons: longevity and inflation risks may remain unhedged.'],
      ], [0.22,0.68], 'Institutional investment approaches'),
      (88,71): table(['Feature','Defined benefit (DB)','Defined contribution (DC)'], [
        ['Benefit payments','Defined by contract between employee and pension plan',
         'Determined by performance of investments chosen by participant'],
        ['Contributions','Employer is primary contributor; contribution size depends on several factors',
         'Employee is typically primary contributor'],
        ['Decision making','Pension fund','Employee'],
        ['Investment, mortality, and longevity risk','Employer bears the risk','Employee bears the risk'],
      ], [0.22,0.34,0.34], 'DB and DC pension plans'),
      (89,72): table(['Factor','Impact on defined-benefit liability'], [
        ['Service','Longer service or tenure increases benefit payments.'],
        ['Salary','Faster growth in salaries or earnings increases benefit payments.'],
        ['Additional or matching contributions','Often rewarded by a step increase in benefit payments.'],
        ['Mortality and longevity assumptions','Longer life expectancy increases obligations.'],
        ['Expected vesting','Lower employee turnover increases expected vesting.'],
        ['Expected investment returns','May lead to a higher discount rate and lower measured liability.'],
        ['Discount rate','A higher rate lowers the present value of benefits and thus the liability.'],
      ], [0.29,0.61], 'Factors affecting defined-benefit liabilities'),
      (90,74): table(['Category','Variable','Impact on risk tolerance'], [
        ['Plan status','Funded status (surplus or deficit)',
         'Higher funded status implies greater risk tolerance because the plan can absorb losses and remain funded.'],
        ['Sponsor financial status and profitability','Debt to total assets; current and expected profitability',
         'Lower debt ratios and higher profitability imply greater risk tolerance.'],
        ['Sponsor financial status and profitability','Size of plan relative to sponsor market capitalization',
         'Larger sponsor size relative to plan size implies greater risk tolerance.'],
      ], [0.22,0.29,0.39], 'Factors affecting pension-plan risk tolerance'),
      (91,74): table(['Category','Variable','Impact on risk tolerance'], [
        ['Common sponsor and pension-fund risks',
         'Correlation of sponsor operating results with pension asset returns',
         'Lower correlation implies greater risk tolerance, other things equal.'],
        ['Plan features','Early-retirement provision; lump-sum distribution provision',
         'Such options shorten liability duration and imply lower risk tolerance, other things equal.'],
        ['Workforce characteristics','Age; active lives relative to retired lives',
         'Younger workforce and more active lives increase liability duration and risk tolerance.'],
      ], [0.22,0.29,0.39], 'Factors affecting pension-plan risk tolerance (continued)'),
      (94,77): table(['Sovereign wealth fund type','Objective'], [
        ['Budget stabilization','Insulate the budget and economy from commodity-price volatility and external shocks.'],
        ['Development','Fund priority socioeconomic projects, usually infrastructure.'],
        ['Savings','Share wealth across generations by transforming nonrenewable assets into diversified financial assets.'],
        ['Reserve','Reduce the negative carry cost of reserves or earn higher return on ample reserves.'],
        ['Pension reserve','Meet identified future pension-related contingent liabilities on the government balance sheet.'],
      ], [0.25,0.65], 'Sovereign wealth fund types') + r'\par\noindent 图中批注：预算稳定型基金风险承受能力较低、期限较短、流动性需求较高，偏重债券；发展与储蓄基金期限较长、流动性需求较低，可投资基础设施、股票和另类资产；养老金储备基金在积累与消耗阶段的风险和流动性需求不同。',
      (96,78): table(['Feature','Budget stabilization fund'], [
        ['Investment objective','Preserve capital: return above inflation with low probability of loss. Avoid cyclical assets correlated with government revenue.'],
        ['Liabilities','Uncertain; linked to commodity prices or cyclical industries.'],
        ['Investment horizon','Short-term'],
        ['Liquidity needs','High'],
        ['Asset allocation','Fixed income and cash'],
      ], [0.25,0.65], 'Budget stabilization fund profile'),
      (97,78): table(['Feature','Development fund'], [
        ['Investment objective','Support national economic development and long-term growth; earn a real return above domestic GDP or productivity growth.'],
        ['Liabilities','Usually uncertain or not clearly defined.'],
        ['Investment horizon','Long for infrastructure and industrial development; medium for medical research.'],
        ['Liquidity needs','Typically low, depending on the strategic initiatives.'],
        ['Asset allocation','Infrastructure and private capital; often limited flexibility because of a narrow investment universe.'],
      ], [0.25,0.65], 'Development fund profile'),
      (98,79): table(['Feature','Savings fund'], [
        ['Investment objective','Transfer wealth to future generations; maintain purchasing power in perpetuity while funding ongoing government activities.'],
        ['Liabilities','Transfer wealth after natural wealth sources are depleted.'],
        ['Investment horizon','Long-term'],
        ['Liquidity needs','Low'],
        ['Asset allocation','Growth assets: equities and alternatives; follows the endowment model.'],
      ], [0.25,0.65], 'Savings fund profile'),
      (99,79): table(['Feature','Reserve fund'], [
        ['Investment objective','Earn more than the cost of monetary-stabilization bonds, eliminating negative carry on excess foreign-exchange reserves.'],
        ['Liabilities','Central-bank monetary-stabilization bonds.'],
        ['Investment horizon','Long-term'],
        ['Liquidity needs','Lower than stabilization funds, higher than savings funds.'],
        ['Asset allocation','Equities and bonds; fewer alternatives.'],
      ], [0.25,0.65], 'Reserve fund profile'),
      (100,80): table(['Feature','Pension reserve fund'], [
        ['Investment objective','Earn enough to meet future unfunded pension, social-security, and health-care liabilities as they arise.'],
        ['Liabilities','Prefund contingent pension-related liabilities on the government balance sheet.'],
        ['Investment horizon','Generally long-term.'],
        ['Liquidity needs','Accumulation: relatively illiquid investments; decumulation: liquid, high-quality fixed income.'],
        ['Asset allocation','Equities and alternatives during accumulation; follows the endowment model.'],
      ], [0.25,0.65], 'Pension reserve fund profile'),
      (108,88): table(['Product','Bearer of investment risk','Account'], [
        ['Whole and term life insurance','Company','General account'],
        ['Universal life insurance','Company','General account'],
        ['Fixed annuities','Company','General account'],
        ['Variable life insurance','Policyholder','Separate account'],
        ['Variable annuities','Policyholder','Separate account'],
      ], [0.46,0.22,0.22], 'Insurance products and investment risk'),
      (115,93): table(['Action','Impact on factor','Impact on equity-capital volatility'], [
        ['Diversified, high-quality, and liquid fixed-income investments',
         r'Decrease \(\sigma_{\Delta A/A}\)','Decrease'],
        ['Derivative transparency and collateralization',
         r'Decrease \(\sigma_{\Delta A/A}\) and \(\sigma_{\Delta L/L}\); increase \(\rho\)','Decrease'],
        ['Common-stock investments',
         r'Increase \(\sigma_{\Delta A/A}\); lower \(\rho\)','Increase'],
      ], [0.36,0.32,0.22], 'Risk-management actions'),
      (116,93): table(['Action','Impact on factor','Impact on equity-capital volatility'], [
        ['Surrender penalties for insurance contracts; predictable underwriting losses; diversification of insurance business',
         r'Decrease \(\sigma_{\Delta L/L}\)','Decrease'],
        ['Catastrophic insurance risk',r'Increase \(\sigma_{\Delta L/L}\)','Increase'],
      ], [0.36,0.32,0.22], 'Risk-management actions (continued)'),
      (117,94): table(['Action','Impact on factor','Impact on equity-capital volatility'], [
        ['Prepayment penalties on debt/loan investments; variable annuities; matching asset and liability durations and option exposures',
         r'Increase \(\rho\)','Decrease'],
      ], [0.36,0.32,0.22], 'Risk-management actions (continued)'),
      (121,101): table(['Trade','Price','Size','Prevailing bid','Prevailing offer'], [
        ['1','10.21','400','10.19','10.21'],
        ['2','10.23','600','10.20','10.22'],
      ], [0.16,0.17,0.17,0.20,0.20], 'Effective-spread example') + r'''
\[
\begin{aligned}
\text{Trade 1 spread} &=2(10.21-(10.19+10.21)/2)=0.02,\\
\text{Trade 1 cost} &=400(10.21-(10.19+10.21)/2)=\$4,\\
\text{Trade 2 spread} &=2(10.23-(10.20+10.22)/2)=0.04,\\
\text{Trade 2 cost} &=600(10.23-(10.20+10.22)/2)=\$12.
\end{aligned}
\]
The average effective spread is \((0.02+0.04)/2=0.03\). The total mid-quote transaction-cost estimate is \(\$4+\$12=\$16\).''',
      (119,100): r'''A portfolio manager wants to buy 1,000 shares. Three dealers place the following limit orders:''' + '\n' +
        table(['Side','Dealer','Price','Size'], [
          ['Bid','BM','\$98.85','600'],['Bid','BY','\$98.84','500'],
          ['Bid','BS','\$98.82','700'],['Ask','BS','\$100.49','200'],
          ['Ask','BM','\$100.51','1,000'],['Ask','BY','\$100.55','500'],
        ], [0.20,0.22,0.25,0.23], 'Dealer quotations') + r'''
\par Dealer spreads are BM \$1.66, BY \$1.71, and BS \$1.67. The market inside spread is \(\$100.49-\$98.85=\$1.64\); the midquote is \((\$100.49+\$98.85)/2=\$99.67\).''',
      (124,103): r'''BM wants to buy 3,000 JinSan shares and is filled in two trades.''' + '\n' +
        table(['Trade','Price','Total trade volume','BM trade size'], [
          ['1','\$20.34','10,000','1,000'],['2','\$20.35','15,000','2,000'],
          ['3','\$20.34','10,000',''],['4','\$20.39','20,000',''],
        ], [0.16,0.20,0.28,0.26], 'VWAP trading-cost example', 'scriptsize') + r'''
\[
\begin{aligned}
\text{Trade VWAP} &=(1000\times20.34+2000\times20.35)/3000=\$20.3467,\\
\text{Benchmark VWAP} &=\frac{10000(20.34)+15000(20.35)}{55000}\\
&\quad+\frac{10000(20.34)+20000(20.39)}{55000}=\$20.3609,\\
\text{VWAP trading cost} &=3000(20.3467-20.3609)=-\$42.6.
\end{aligned}
\]''',
    }
    for (num,page),body in fixes.items():
        s = replace_block(s, num, page, body)
    path.write_text(s)
    print('Core 2:',len(fixes),'image blocks proofread')


def core3():
    path = ROOT/'Core 3 Performance Measurement 笔记.tex'
    s = path.read_text()
    s = s.replace('\\graphicspath{{./}{processed_files/}}', '\\graphicspath{{./}{extracted_files/}}')
    s = s.replace(r'\usepackage{amsmath,amssymb,graphicx,geometry}',
                  r'\usepackage{amsmath,amssymb,graphicx,geometry,longtable,array}')
    manager_rows = [
        ['Value portfolio manager','78\%','0.99','75\%','0.32'],
        ['Small-cap value equities','20\%','2.39','25\%','1.52'],
        ['Large-cap value equities','58\%','0.51','50\%','-0.28'],
        ['Growth portfolio manager','22\%','0.82','25\%','-1.08'],
        ['Large-cap growth equities','22\%','0.82','25\%','-1.08'],
        ['Total','100\%','0.95','100\%','-0.03'],
    ]
    manager_table = table(['Portfolio component','Fund weight','Fund return','Benchmark weight','Benchmark return'],
                          manager_rows,[0.30,0.15,0.15,0.15,0.15],
                          'Value and growth manager attribution', 'scriptsize')
    beginning_rows = [
        ['Beginning assets (31 Aug)','','100','98.3','116.83','137.69','452.82'],
        ['6 Sep','0.80','','16','','-5.5','10.5'],
        ['10 Sep','0.67','12','','','','12'],
        ['18 Sep','0.40','','','','-18','-18'],
        ['26 Sep','0.13','','-7','','-3.5','-10.5'],
        ['29 Sep','0.03','','-2.5','','','-2.5'],
        ['Ending assets (30 Sep)','','121.36','107.90','119.65','107.35','456.26'],
    ]
    beginning_headers = ['Item','Cash-flow weight','A','B','C','D','Total']
    beginning_widths = [0.28,0.16,0.09,0.09,0.09,0.09,0.10]
    fixes = {
      (12,7): table(['Factor','Portfolio sensitivity','Benchmark sensitivity','Difference',
                     'Factor return','Contribution','Share of total'], [
        ['RMRF','0.95','1.00','-0.05','5.52\%','-0.28\%','-13.30\%'],
        ['SMB','-1.05','-1.00','-0.05','-3.35\%','0.17\%','8.10\%'],
        ['HML','0.40','0.00','0.40','5.10\%','2.04\%','98.40\%'],
        ['WML','0.05','0.03','0.02','9.63\%','0.19\%','9.30\%'],
        ['Factor tilts return','','','','','2.12\%','102.40\%'],
        ['Security selection','','','','','-0.05\%','-2.40\%'],
        ['Active return','','','','','2.07\%','100.00\%'],
      ], [0.14,0.14,0.14,0.10,0.12,0.13,0.13],
         'Factor sensitivity and active-return attribution', 'scriptsize'),
      (14,9): table(['Duration bucket','Sector','Duration effect','Curve effect',
                     'Sector allocation','Bond selection','Total'], [
        ['Short','Government','','','','',''],
        ['Short','Corporate','','','','',''],
        ['Short','Total','0.40\%','0.12\%','0.04\%','0.00\%','0.56\%'],
        ['Mid','Government','','','','',''],
        ['Mid','Corporate','','','','',''],
        ['Mid','Total','0.23\%','0.03\%','-0.05\%','0.00\%','0.21\%'],
        ['Long','Government','','','','',''],
        ['Long','Corporate','','','','',''],
        ['Long','Total','-1.25\%','0.37\%','-0.22\%','0.13\%','-0.97\%'],
        ['Total','','-0.62\%','0.52\%','-0.23\%','0.13\%','-0.20\%'],
      ], [0.16,0.16,0.13,0.11,0.13,0.12,0.09],
         'Fixed-income attribution; portfolio underperformed benchmark by 20 bps', 'scriptsize'),
      (15,10): table(['Bond','Yield','Roll','Shift','Slope','Curvature','Spread','Specific','Residual','Total'], [
        ['1','-0.19\%','-0.04\%','0.43\%','0.01\%','0.15\%','0.00\%','0.00\%','-0.01\%','0.35\%'],
        ['2','-0.22\%','-0.03\%','0.71\%','0.04\%','0.04\%','0.00\%','0.00\%','-0.03\%','0.52\%'],
        ['3','0.12\%','0.01\%','-0.48\%','0.05\%','0.09\%','0.00\%','0.00\%','-0.01\%','-0.22\%'],
        ['4','-0.11\%','-0.02\%','0.21\%','0.05\%','0.05\%','0.04\%','0.02\%','-0.02\%','0.22\%'],
        ['5','0.12\%','0.01\%','-0.35\%','-0.02\%','-0.02\%','-0.07\%','0.00\%','0.02\%','-0.31\%'],
        ['6','-0.39\%','-0.03\%','1.41\%','-0.26\%','-0.11\%','0.30\%','0.00\%','-0.04\%','0.88\%'],
        ['7','0.78\%','0.06\%','-2.82\%','0.52\%','0.33\%','-0.60\%','0.15\%','-0.05\%','-1.63\%'],
        ['Total','0.11\%','-0.04\%','-0.89\%','0.39\%','0.53\%','-0.33\%','0.17\%','-0.14\%','-0.20\%'],
      ], [0.09,0.09,0.08,0.09,0.09,0.11,0.09,0.10,0.09,0.07],
         'Bond-level attribution example', 'scriptsize'),
      (16,11): table(['Decision process','Relative to benchmark','Absolute'], [
        ['Bottom up','Position marginal contribution to tracking risk','Position marginal contribution to total risk'],
        ['Top down','Attribute tracking risk to relative allocation and selection decisions',
         'Factor marginal contribution to total and specific risk'],
        ['Factor based','Factor marginal contribution to tracking risk and active specific risk',
         'Factor marginal contribution to total and specific risk'],
      ], [0.20,0.35,0.35], 'Attribution by investment-decision process'),
      (17,12): r'''Benchmark: 50\% large-cap value, 25\% small-cap value, and 25\% large-cap growth equities. The fund sponsor hires value and growth portfolio managers.
''' + manager_table,
      (18,12): r'''For the value portfolio manager (macro decision):
\[
\begin{aligned}
\text{Allocation effect} &=(78\%-75\%)(0.32-(-0.03))=0.01,\\
\text{Selection effect} &=75\%(0.99-0.32)=0.50,\\
\text{Interaction effect} &=(78\%-75\%)(0.99-0.32)=0.02.
\end{aligned}
\]
''' + manager_table,
      (19,12): r'''For the growth portfolio manager (macro decision):
\[
\begin{aligned}
\text{Allocation effect} &=(22\%-25\%)(-1.08-(-0.03))=0.03,\\
\text{Selection effect} &=25\%(0.82-(-1.08))=0.475,\\
\text{Interaction effect} &=(22\%-25\%)(0.82-(-1.08))=-0.057.
\end{aligned}
\]
''' + manager_table,
      (20,13): r'''For small-cap value equities (micro decision):
\[
\begin{aligned}
\text{Allocation effect} &=(20\%-25\%)(1.52-(-0.03))=-0.08,\\
\text{Selection effect} &=25\%(2.39-1.52)=0.21,\\
\text{Interaction effect} &=(20\%-25\%)(2.39-1.52)=-0.04.
\end{aligned}
\]
''' + manager_table,
      (22,14): table(['','Return based','Holding based','Transaction based'], [
        ['Advantage','Easiest','','Most accurate'],
        ['Disadvantage','Least accurate','Ignores timing or trading effect','Time-consuming'],
        ['Suitable for','No holding data; marketing','Passive investment','Active investment'],
      ], [0.16,0.24,0.25,0.25], 'Attribution-method comparison') +
        r'\par The choice depends on data availability and quality, client reporting requirements, and investment-decision complexity.',
      (33,24): table(['Month','Monthly return','Cumulative return','Drawdown','Cumulative drawdown','Note'], [
        ['Jan 2011','2.37\%','2.37\%','','0.00\%',''],
        ['Feb 2011','3.43\%','5.88\%','','0.00\%',''],
        ['Mar 2011','0.04\%','5.92\%','','0.00\%',''],
        ['Apr 2011','2.96\%','9.06\%','','0.00\%',''],
        ['May 2011','-1.13\%','7.83\%','-1.13\%','-1.13\%','Drawdown begins'],
        ['Jun 2011','-1.67\%','6.03\%','-1.67\%','-2.78\%',''],
        ['Jul 2011','-2.03\%','3.87\%','-2.03\%','-4.75\%',''],
        ['Aug 2011','-5.43\%','-1.77\%','-5.43\%','-9.93\%',''],
        ['Sep 2011','-7.03\%','-8.67\%','-7.03\%','-16.26\%','Maximum drawdown'],
        ['Oct 2011','10.93\%','1.31\%','','-7.11\%','Recovery begins'],
        ['Nov 2011','-0.22\%','1.09\%','-0.22\%','-7.31\%',''],
        ['Dec 2011','1.02\%','2.12\%','','-6.36\%',''],
        ['Jan 2012','4.48\%','6.69\%','','-2.17\%',''],
        ['Feb 2012','4.32\%','11.30\%','','0.00\%','Recovered'],
      ], [0.17,0.15,0.16,0.12,0.17,0.13], 'Monthly returns and drawdown', 'scriptsize'),
      (34,33): table(['Fee component','Rate'], [
        ['Standard fee','0.50\%'],['Base fee','0.25\%'],['Sharing on active return beyond base fee','20\%'],
        ['Breakeven active return','1.50\%'],['Maximum annual fee','0.75\%'],
      ], [0.65,0.25], 'Sample fee structure') + r'\par\noindent 图中批注：标准费是另一种固定收费结构；底费为固定保底收费；分成费按超出底费的主动回报计算；最高年费封顶为 0.75\%。' + '\n' +
        table(['Active return',r'\(\leq0.25\%\)','1.00\%','1.50\%','2.00\%',r'\(\geq2.75\%\)'], [
          ['Billed fee','0.25\%','0.40\%','0.50\%','0.60\%','0.75\%'],
          ['Net active return',r'\(\leq0.00\%\)','0.60\%','1.00\%','1.40\%',r'\(\geq2.00\%\)'],
        ], [0.19,0.14,0.14,0.14,0.14,0.14], 'Numerical examples for annual periods', 'scriptsize'),
      (43,42): table(beginning_headers, beginning_rows + [
        ['Share of total beginning assets','','22.08\%','21.71\%','25.80\%','30.41\%','100.00\%'],
      ], beginning_widths, 'Beginning-assets weighting method; amounts in thousands of dollars', 'scriptsize'),
      (44,42): table(['Portfolio','Share of beginning assets','September return'], [
        ['A','22.08\%','8.67\%'],['B','21.71\%','2.82\%'],
        ['C','25.80\%','2.41\%'],['D','30.41\%','-2.66\%'],
        ['Total','100.00\%','2.34\%'],
      ], [0.30,0.30,0.30], 'Beginning-assets composite return'),
      (45,43): table(beginning_headers, beginning_rows + [
        ['Beginning assets + weighted cash flows','','108.00','110.08','116.83','125.62','460.54'],
        ['Share of total','','23.45\%','23.90\%','25.37\%','27.28\%','100.00\%'],
      ], beginning_widths, 'Beginning assets plus weighted cash flows; thousands of dollars', 'scriptsize'),
      (46,43): table(['Portfolio','Share of beginning assets + weighted flows','September return'], [
        ['A','23.45\%','8.67\%'],['B','23.90\%','2.82\%'],
        ['C','25.37\%','2.41\%'],['D','27.28\%','-2.66\%'],
        ['Total','100.00\%','2.59\%'],
      ], [0.30,0.30,0.30], 'Weighted-cash-flow composite return'),
    }
    for (num,page),body in fixes.items():
        s = replace_block(s, num, page, body)
    path.write_text(s)
    print('Core 3:',len(fixes),'image blocks proofread')


if __name__ == '__main__':
    for part in sys.argv[1:]:
        {'core1':core1,'core2':core2,'core3':core3}[part]()
