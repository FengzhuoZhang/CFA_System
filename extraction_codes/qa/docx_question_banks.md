# Line-by-line proofread: Word question banks

I compared the complete Word text, in reading order, with the displayed text of
each LaTeX file. The comparison script (`compare_docx_text.py`) records every
nonmatching word span with a source line and LaTeX line. I reviewed those spans
against the original Word content and checked every embedded screenshot for
text, formulas, and table values. The screenshots are text-only, so their content
is represented as LaTeX text/math/tables rather than saved pictures.

| Original Word file | Source lines checked | Embedded screenshots checked | Remaining comparison blocks | Review notes |
| --- | ---: | ---: | ---: | --- |
| Core 1 Asset Allocation 题库.docx | 1–2,203 | 15 | 121 | Restored the full wording of the Cambo forecasting table and Young answer tables; checked the utility, risk-premium, and present-value equations. |
| Core 2 Portfolio Construction 题库.docx | 1–2,553 | 20 | 100 | Restored all five pension-risk justifications; checked bond-return, tax-bracket, allocation, and trading-spread images. The source tax explanation has a contradictory phrase; the LaTeX correctly states that the 26.67% distractor omits tax above EUR 1 million. |
| Core 3 Performance Measurement 题库.docx | 1–1,809 | 8 | 58 | Checked Sortino and performance-return equations and every row of the dated cash-flow table. |
| Core 4 Derivatives and Risk Management 题目.docx | 1–2,059 | 65 | 242 | Checked the CTD/BPV table, futures and swap equations, currency-return equations, and restored the full wording of three currency-hedging decision tables. |
| Core5：Ethical and ProfessionalStandards题库.docx | 1–2,440 | 2 | 25 | Checked the Jollie case text and Omega OTC policy table. |
| Pathway-Portfolio Management 题库.docx | 1–3,720 | 63 | 222 | Checked attribution and factor-risk tables, trading-cost equations, and all seven question/solution table pairs. Restored the source wording in long trading answers and the grouped numeric-table headings. |

The 768 remaining comparison blocks are accounted for by math notation
(subscripts, superscripts, symbols, and rendered fractions), table cell reading
order, repaired line-wrap hyphens, wording inside screenshots, and removed
`Original table layout (PDF p. …)` image placeholders. For each file, the
complete block list is in `qa/diffs/`. The source has 140,120 word tokens; the
checker aligned 137,864 exactly. The remaining spans were inspected in their
source context; they do not indicate an unreviewed prose section.

Reproduce the text comparison from the workspace root:

```sh
python3 extraction_codes/qa/compare_docx_text.py
```

The main corrections are saved in the corresponding scripts under
`extraction_codes/docx/` and are applied by `extraction_codes/rebuild.py`.
