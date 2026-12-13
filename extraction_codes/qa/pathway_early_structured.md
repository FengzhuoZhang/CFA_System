# Pathway PDF: second pass of structured screenshots, pages 1–64

The source screenshots were opened individually and checked against the
corresponding LaTeX image block. Corrections are reproducible through
`pdf/proofreading/fix_pathway_early_verbatim.py`, which runs after the raw-OCR
line proof script.

| Source page/image | Check and correction |
| --- | --- |
| 1 / 1 | Restored complete factor descriptions for all seven rows and the Chinese Yield and Quality annotations. |
| 12 / 1 | Restored each cell's exact Fundamental/Quantitative wording; the earlier table shortened six descriptions. |
| 15 / 1 | Verified all 4×7 data values; added the four handwritten P/E calculations and Chinese answer notes. Restored the full question instruction. |
| 19 / 1–2 | Both retained graphics contain plotted yield series, so the mixed text/graph images are appropriate pictures. |
| 27 / 1 | Checked all nine factor scores, returns, and two rank columns; restored the original column labels. |
| 29 / 1 | Restored classification instructions and exact table headings. Removed two 50% values that the first extraction incorrectly placed on individual component rows; the 50% weights belong to the forward-looking categories. |
| 29 / 2 | Restored the full Z-score and value-inclusion-factor explanation; checked all value/growth variables. |
| 33 / 1–2 | Confirmed the active-return and active-share equations, all four sets of portfolio/benchmark weights, underweights, overweights, and active-share totals. One corrected block represents both screenshots. |
| 43 / 1 | Fixed a substantive transpose: Top-Down/Bottom-Up are rows and Systematic/Discretionary are columns. Restored every quadrant bullet. |
| 44 / 1 | Restored objective and constraint wording in both framework columns. |
| 48 / 1 | Checked all long/short portfolio numbers; restored the three English questions and Chinese annotations. |
| 51 / 1 | Restored liability-type headings, examples, and interest-rate-risk descriptions, including the Type III/IV shared modeling note. |
| 53 / 1 | Restored both introductory sentences and full market-value units; checked all four rows across three portfolios. |
| 64 / 1 | Checked the multiple/single-liability inequalities and preserved the source's small “tiny” note under the convexity inequality. |

The original page 43 diagram is text arranged on two axes. Its LaTeX table now
preserves those axes and is fully editable text. The corrected Pathway file
compiles with XeLaTeX, and the scoped correction script is idempotent.
