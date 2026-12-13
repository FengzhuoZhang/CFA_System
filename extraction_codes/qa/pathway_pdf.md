# Pathway–Portfolio Management PDF: line-by-line proofreading

Source: `original_files/Pathway-Portfolio Management 笔记.pdf` (172 pages).

Output: `extracted_files/Pathway-Portfolio Management 笔记.tex`.

Method: compare every PDF text-layer line, in page order, with its LaTeX line after the same Unicode/TeX escaping; map every embedded PDF image to its LaTeX block by page position; visually read all text-bearing screenshots against the source images; retain only images with a real chart or diagram. An independent macOS Vision OCR pass was used to triage discrepancies, followed by visual correction. The separate `pathway_retained_graphics.md` records the 43 retained figures.

Native text: **4,356 lines**, all matched exactly on their corresponding source page. Embedded images: **200**, including **43 retained figures**. One duplicate raw OCR block on page 33 was removed because its complete table is already transcribed in the adjacent corrected block.

## Page-by-page coverage

| Source page | Native lines | Text screenshot blocks | Retained figures | Proofreading result |
|---:|---:|---|---|---|
| 1 | 21 | `pw_p001_i1.png` (33 OCR lines) | — | Restored complete style descriptions and visible Chinese annotations. |
| 2 | 37 | — | — | Native lines matched. |
| 3 | 38 | — | — | Native lines matched. |
| 4 | 37 | — | — | Native lines matched. |
| 5 | 28 | — | — | Native lines matched. |
| 6 | 26 | — | `pw_p006_i1.png` | Native lines matched; screenshot/figure visually checked. |
| 7 | 38 | — | — | Native lines matched. |
| 8 | 38 | — | — | Native lines matched. |
| 9 | 38 | — | — | Native lines matched. |
| 10 | 37 | — | — | Native lines matched. |
| 11 | 29 | — | — | Native lines matched. |
| 12 | 25 | `pw_p012_i1.png` (34 OCR lines) | — | Restored the subjective/objective comparison wording. |
| 13 | 37 | — | — | Native lines matched. |
| 14 | 35 | — | — | Native lines matched. |
| 15 | 26 | `pw_p015_i1.png` (57 OCR lines) | — | Restored valuation table annotations and selection reasoning. |
| 16 | 32 | — | — | Native lines matched. |
| 17 | 29 | — | `pw_p017_i1.png` | Native lines matched; screenshot/figure visually checked. |
| 18 | 40 | — | — | Native lines matched. |
| 19 | 13 | — | `pw_p019_i1.png`, `pw_p019_i2.png` | Native lines matched; screenshot/figure visually checked. |
| 20 | 16 | `pw_p020_i1.png` (9 OCR lines) | `pw_p020_i2.png` | Restored factor-return regression equations. |
| 21 | 38 | — | — | Native lines matched. |
| 22 | 39 | — | — | Native lines matched. |
| 23 | 38 | — | — | Native lines matched. |
| 24 | 38 | — | — | Native lines matched. |
| 25 | 38 | — | — | Native lines matched. |
| 26 | 27 | — | — | Native lines matched. |
| 27 | 23 | `pw_p027_i1.png` (60 OCR lines) | — | Restored IC and rank-IC comparison wording. |
| 28 | 38 | — | — | Native lines matched. |
| 29 | 8 | `pw_p029_i1.png` (42 OCR lines), `pw_p029_i2.png` (16 OCR lines) | — | Restored forward and historical style-score category rows and source table wording. |
| 30 | 13 | `pw_p030_i1.png` (14 OCR lines), `pw_p030_i2.png` (25 OCR lines) | — | Restored regression equations and HBSA/RBSA table; one source line cropped. |
| 31 | 25 | `pw_p031_i1.png` (5 OCR lines), `pw_p031_i2.png` (11 OCR lines) | — | Restored active-return equations and factor definitions. |
| 32 | 38 | — | — | Native lines matched. |
| 33 | 25 | `pw_p033_i1.png` (1 OCR lines), `pw_p033_i2.png` (merged transcription) | — | Removed duplicate raw OCR; restored active-share totals. |
| 34 | 34 | `pw_p034_i1.png` (2 OCR lines), `pw_p034_i2.png` (1 OCR lines) | — | Restored two active-risk equations. |
| 35 | 39 | — | — | Native lines matched. |
| 36 | 26 | — | `pw_p036_i1.png` | Native lines matched; screenshot/figure visually checked. |
| 37 | 35 | — | — | Native lines matched. |
| 38 | 3 | `pw_p038_i1.png` (16 OCR lines), `pw_p038_i2.png` (65 OCR lines), `pw_p038_i3.png` (26 OCR lines) | — | Restored variance formulas, attribution table, and factor-model example. |
| 39 | 16 | `pw_p039_i1.png` (13 OCR lines), `pw_p039_i2.png` (57 OCR lines) | — | Restored relative-risk formulas and attribution table. |
| 40 | 28 | — | `pw_p040_i1.png` | Native lines matched; screenshot/figure visually checked. |
| 41 | 38 | — | — | Native lines matched. |
| 42 | 38 | — | — | Native lines matched. |
| 43 | 27 | `pw_p043_i1.png` (25 OCR lines) | — | Corrected top-down/bottom-up table orientation. |
| 44 | 22 | `pw_p044_i1.png` (23 OCR lines) | — | Restored absolute and relative framework wording. |
| 45 | 12 | `pw_p045_i1.png` (15 OCR lines), `pw_p045_i2.png` (10 OCR lines) | — | Native lines matched; screenshot/figure visually checked. |
| 46 | 39 | — | — | Native lines matched. |
| 47 | 39 | — | — | Native lines matched. |
| 48 | 26 | `pw_p048_i1.png` (54 OCR lines) | — | Restored the complete case-question wording. |
| 49 | 39 | — | — | Native lines matched. |
| 50 | 36 | — | — | Native lines matched. |
| 51 | 24 | `pw_p051_i1.png` (46 OCR lines) | — | Restored the liability table wording. |
| 52 | 37 | — | — | Native lines matched. |
| 53 | 12 | `pw_p053_i1.png` (24 OCR lines), `pw_p053_i2.png` (8 OCR lines) | — | Restored the immunization comparison wording. |
| 54 | 28 | — | `pw_p054_i1.png` | Native lines matched; screenshot/figure visually checked. |
| 55 | 30 | `pw_p055_i1.png` (2 OCR lines), `pw_p055_i2.png` (2 OCR lines) | — | Restored convexity formulas; second numerator cropped in source. |
| 56 | 16 | — | `pw_p056_i1.png` | Native lines matched; screenshot/figure visually checked. |
| 57 | 5 | — | `pw_p057_i1.png`, `pw_p057_i2.png` | Native lines matched; screenshot/figure visually checked. |
| 58 | 2 | — | `pw_p058_i1.png`, `pw_p058_i2.png` | Native lines matched; screenshot/figure visually checked. |
| 59 | 16 | — | `pw_p059_i1.png` | Native lines matched; screenshot/figure visually checked. |
| 60 | 14 | `pw_p060_i1.png` (5 OCR lines) | `pw_p060_i2.png` | Restored single-liability immunization conditions. |
| 61 | 25 | — | `pw_p061_i1.png`, `pw_p061_i2.png` | Native lines matched; screenshot/figure visually checked. |
| 62 | 33 | — | `pw_p062_i1.png` | Native lines matched; screenshot/figure visually checked. |
| 63 | 26 | — | — | Native lines matched. |
| 64 | 23 | `pw_p064_i1.png` (14 OCR lines) | — | Restored multiple- and single-liability comparison wording. |
| 65 | 33 | `pw_p065_i1.png` (7 OCR lines) | — | Restored futures BPV formulas. |
| 66 | 24 | `pw_p066_i1.png` (11 OCR lines), `pw_p066_i2.png` (3 OCR lines) | — | Restored futures hedge example and swap BPV formula. |
| 67 | 40 | — | — | Native lines matched. |
| 68 | 34 | — | — | Native lines matched. |
| 69 | 15 | `pw_p069_i1.png` (10 OCR lines), `pw_p069_i2.png` (26 OCR lines) | — | Restored swap-hedge arithmetic and scenario payout table. |
| 70 | 38 | — | — | Native lines matched. |
| 71 | 36 | `pw_p071_i1.png` (1 OCR lines) | — | Restored BPV hedge relation. |
| 72 | 38 | — | — | Native lines matched. |
| 73 | 39 | — | — | Native lines matched. |
| 74 | 38 | — | — | Native lines matched. |
| 75 | 38 | — | — | Native lines matched. |
| 76 | 39 | — | — | Native lines matched. |
| 77 | 39 | — | — | Native lines matched. |
| 78 | 39 | — | — | Native lines matched. |
| 79 | 39 | — | — | Native lines matched. |
| 80 | 37 | — | — | Native lines matched. |
| 81 | 37 | — | — | Native lines matched. |
| 82 | 26 | — | `pw_p082_i1.png`, `pw_p082_i2.png`, `pw_p082_i3.png` | Native lines matched; screenshot/figure visually checked. |
| 83 | 32 | — | `pw_p083_i1.png` | Native lines matched; screenshot/figure visually checked. |
| 84 | 19 | `pw_p084_i2.png` (16 OCR lines) | `pw_p084_i1.png` | Restored bond roll-down example and corrected £ currency. |
| 85 | 23 | — | `pw_p085_i1.png` | Native lines matched; screenshot/figure visually checked. |
| 86 | 24 | `pw_p086_i1.png` (24 OCR lines) | — | Native lines matched; screenshot/figure visually checked. |
| 87 | 13 | `pw_p087_i1.png` (10 OCR lines) | `pw_p087_i2.png` | Native lines matched; screenshot/figure visually checked. |
| 88 | 8 | `pw_p088_i1.png` (9 OCR lines), `pw_p088_i2.png` (11 OCR lines) | — | Native lines matched; screenshot/figure visually checked. |
| 89 | 15 | `pw_p089_i2.png` (20 OCR lines) | `pw_p089_i1.png` | Native lines matched; screenshot/figure visually checked. |
| 90 | 21 | — | `pw_p090_i1.png`, `pw_p090_i2.png`, `pw_p090_i3.png` | Native lines matched; screenshot/figure visually checked. |
| 91 | 18 | `pw_p091_i1.png` (52 OCR lines) | `pw_p091_i2.png` | Native lines matched; screenshot/figure visually checked. |
| 92 | 12 | `pw_p092_i2.png` (33 OCR lines), `pw_p092_i3.png` (16 OCR lines) | `pw_p092_i1.png` | Restored Australian government-bond table and portfolio duration/convexity calculations. |
| 93 | 0 | `pw_p093_i1.png` (10 OCR lines), `pw_p093_i2.png` (10 OCR lines), `pw_p093_i3.png` (5 OCR lines) | — | Corrected screenshot OCR spelling. |
| 94 | 9 | `pw_p094_i1.png` (10 OCR lines), `pw_p094_i2.png` (8 OCR lines), `pw_p094_i3.png` (11 OCR lines) | — | Corrected clipped screenshot word. |
| 95 | 33 | `pw_p095_i1.png` (4 OCR lines) | — | Native lines matched; screenshot/figure visually checked. |
| 96 | 22 | `pw_p096_i2.png` (36 OCR lines) | `pw_p096_i1.png` | Native lines matched; screenshot/figure visually checked. |
| 97 | 15 | `pw_p097_i1.png` (7 OCR lines), `pw_p097_i2.png` (14 OCR lines), `pw_p097_i3.png` (6 OCR lines), `pw_p097_i4.png` (2 OCR lines) | — | Native lines matched; screenshot/figure visually checked. |
| 98 | 0 | `pw_p098_i1.png` (30 OCR lines), `pw_p098_i2.png` (10 OCR lines), `pw_p098_i3.png` (8 OCR lines), `pw_p098_i4.png` (7 OCR lines) | — | Restored introductory context and OCR spelling. |
| 99 | 15 | `pw_p099_i1.png` (9 OCR lines), `pw_p099_i2.png` (8 OCR lines), `pw_p099_i3.png` (2 OCR lines) | — | Corrected option text OCR. |
| 100 | 15 | `pw_p100_i1.png` (1 OCR lines), `pw_p100_i2.png` (12 OCR lines), `pw_p100_i3.png` (10 OCR lines) | — | Restored foreign-currency return equations. |
| 101 | 25 | `pw_p101_i1.png` (1 OCR lines), `pw_p101_i2.png` (38 OCR lines) | — | Restored swap-carry table wording. |
| 102 | 15 | `pw_p102_i1.png` (13 OCR lines), `pw_p102_i2.png` (29 OCR lines) | — | Restored Treasury bond table and option label. |
| 103 | 1 | `pw_p103_i1.png` (24 OCR lines), `pw_p103_i2.png` (30 OCR lines), `pw_p103_i3.png` (14 OCR lines) | — | Restored source table labels and return context. |
| 104 | 21 | `pw_p104_i1.png` (12 OCR lines) | — | Restored barbell/bullet return equations. |
| 105 | 27 | — | `pw_p105_i1.png` | Native lines matched; screenshot/figure visually checked. |
| 106 | 24 | `pw_p106_i1.png` (6 OCR lines) | — | Native lines matched; screenshot/figure visually checked. |
| 107 | 10 | `pw_p107_i1.png` (50 OCR lines), `pw_p107_i2.png` (13 OCR lines) | — | Corrected spread-measure label. |
| 108 | 19 | — | `pw_p108_i1.png` | Native lines matched; screenshot/figure visually checked. |
| 109 | 6 | `pw_p109_i1.png` (30 OCR lines), `pw_p109_i2.png` (10 OCR lines), `pw_p109_i3.png` (12 OCR lines) | — | Restored spread example and interpolation calculations. |
| 110 | 29 | — | `pw_p110_i1.png` | Native lines matched; screenshot/figure visually checked. |
| 111 | 13 | `pw_p111_i1.png` (26 OCR lines), `pw_p111_i2.png` (11 OCR lines), `pw_p111_i3.png` (8 OCR lines) | — | Restored ASW/I-spread interpolation and Z-spread equation. |
| 112 | 38 | — | — | Native lines matched. |
| 113 | 7 | `pw_p113_i1.png` (30 OCR lines), `pw_p113_i2.png` (13 OCR lines), `pw_p113_i3.png` (64 OCR lines) | — | Restored OAS full-value arithmetic and omitted spread-measure matrix columns. |
| 114 | 24 | `pw_p114_i1.png` (22 OCR lines), `pw_p114_i2.png` (5 OCR lines) | — | Native lines matched; screenshot/figure visually checked. |
| 115 | 29 | `pw_p115_i1.png` (15 OCR lines), `pw_p115_i2.png` (5 OCR lines) | — | Restored FRN QM/DM table. |
| 116 | 17 | `pw_p116_i1.png` (13 OCR lines), `pw_p116_i2.png` (24 OCR lines) | — | Restored aligned FRN spread-measure table. |
| 117 | 27 | — | `pw_p117_i1.png` | Native lines matched; screenshot/figure visually checked. |
| 118 | 25 | `pw_p118_i1.png` (9 OCR lines), `pw_p118_i2.png` (3 OCR lines) | — | Corrected answer-label OCR. |
| 119 | 23 | `pw_p119_i1.png` (6 OCR lines), `pw_p119_i2.png` (2 OCR lines) | — | Native lines matched; screenshot/figure visually checked. |
| 120 | 17 | `pw_p120_i1.png` (11 OCR lines), `pw_p120_i2.png` (9 OCR lines) | — | Native lines matched; screenshot/figure visually checked. |
| 121 | 5 | `pw_p121_i1.png` (11 OCR lines), `pw_p121_i2.png` (14 OCR lines), `pw_p121_i3.png` (9 OCR lines) | — | Restored gilt and corporate-bond price/return arithmetic. |
| 122 | 34 | — | — | Native lines matched. |
| 123 | 32 | `pw_p123_i1.png` (20 OCR lines) | — | Native lines matched; screenshot/figure visually checked. |
| 124 | 40 | — | — | Native lines matched. |
| 125 | 14 | `pw_p125_i1.png` (2 OCR lines), `pw_p125_i2.png` (27 OCR lines), `pw_p125_i3.png` (10 OCR lines) | — | Restored industrial-bond table and excess-return calculations. |
| 126 | 27 | — | `pw_p126_i1.png` | Native lines matched; screenshot/figure visually checked. |
| 127 | 29 | `pw_p127_i1.png` (44 OCR lines) | — | Restored expected-excess-return formula, including holding time. |
| 128 | 27 | `pw_p128_i1.png` (26 OCR lines) | — | Native lines matched; screenshot/figure visually checked. |
| 129 | 29 | — | `pw_p129_i1.png` | Native lines matched; screenshot/figure visually checked. |
| 130 | 25 | `pw_p130_i1.png` (10 OCR lines), `pw_p130_i2.png` (1 OCR lines) | — | Native lines matched; screenshot/figure visually checked. |
| 131 | 17 | `pw_p131_i1.png` (8 OCR lines), `pw_p131_i2.png` (3 OCR lines), `pw_p131_i3.png` (18 OCR lines) | — | Native lines matched; screenshot/figure visually checked. |
| 132 | 18 | `pw_p132_i1.png` (21 OCR lines), `pw_p132_i2.png` (5 OCR lines) | — | Native lines matched; screenshot/figure visually checked. |
| 133 | 7 | `pw_p133_i1.png` (21 OCR lines), `pw_p133_i2.png` (10 OCR lines), `pw_p133_i3.png` (9 OCR lines) | — | Restored CDS spread-curve hedge and returns. |
| 134 | 24 | `pw_p134_i1.png` (27 OCR lines) | — | Restored CDS option labels and Chinese annotation. |
| 135 | 20 | — | `pw_p135_i1.png`, `pw_p135_i2.png` | Native lines matched; screenshot/figure visually checked. |
| 136 | 30 | — | `pw_p136_i1.png` | Native lines matched; screenshot/figure visually checked. |
| 137 | 8 | `pw_p137_i1.png` (30 OCR lines), `pw_p137_i2.png` (51 OCR lines), `pw_p137_i3.png` (51 OCR lines) | — | Restored credit roll-down tables and calculations. |
| 138 | 7 | `pw_p138_i1.png` (18 OCR lines), `pw_p138_i2.png` (14 OCR lines), `pw_p138_i3.png` (11 OCR lines) | — | Restored CDS roll-down equations; source arithmetic inconsistency retained. |
| 139 | 16 | `pw_p139_i1.png` (36 OCR lines) | — | Native lines matched; screenshot/figure visually checked. |
| 140 | 0 | `pw_p140_i1.png` (30 OCR lines), `pw_p140_i2.png` (49 OCR lines), `pw_p140_i3.png` (23 OCR lines) | — | Restored expected-excess-return formula for both scenarios. |
| 141 | 17 | `pw_p141_i1.png` (17 OCR lines), `pw_p141_i2.png` (12 OCR lines) | — | Restored CDX strategy return calculations. |
| 142 | 30 | — | — | Native lines matched. |
| 143 | 27 | `pw_p143_i1.png` (13 OCR lines) | — | Corrected OCR spelling. |
| 144 | 17 | `pw_p144_i1.png` (39 OCR lines), `pw_p144_i2.png` (50 OCR lines) | — | Native lines matched; screenshot/figure visually checked. |
| 145 | 23 | — | `pw_p145_i1.png` | Native lines matched; screenshot/figure visually checked. |
| 146 | 27 | `pw_p146_i1.png` (12 OCR lines) | — | Restored multiple-choice option and answer labels. |
| 147 | 39 | — | — | Native lines matched. |
| 148 | 27 | `pw_p148_i1.png` (12 OCR lines) | — | Native lines matched; screenshot/figure visually checked. |
| 149 | 8 | `pw_p149_i1.png` (44 OCR lines), `pw_p149_i2.png` (12 OCR lines) | — | Corrected answer-label OCR. |
| 150 | 26 | `pw_p150_i1.png` (10 OCR lines) | — | Restored VaR equation; source volatility-unit inconsistency flagged. |
| 151 | 29 | — | `pw_p151_i1.png` | Native lines matched; screenshot/figure visually checked. |
| 152 | 36 | — | — | Native lines matched. |
| 153 | 37 | — | — | Native lines matched. |
| 154 | 37 | — | — | Native lines matched. |
| 155 | 26 | — | — | Native lines matched. |
| 156 | 1 | `pw_p156_i1.png` (24 OCR lines), `pw_p156_i2.png` (8 OCR lines), `pw_p156_i3.png` (7 OCR lines) | — | Restored TWAP explanation. |
| 157 | 5 | `pw_p157_i1.png` (9 OCR lines), `pw_p157_i2.png` (7 OCR lines), `pw_p157_i3.png` (6 OCR lines) | — | Native lines matched; screenshot/figure visually checked. |
| 158 | 39 | — | — | Native lines matched. |
| 159 | 40 | — | — | Native lines matched. |
| 160 | 40 | — | — | Native lines matched. |
| 161 | 32 | — | — | Native lines matched. |
| 162 | 30 | `pw_p162_i1.png` (25 OCR lines) | — | Restored Chinese handwritten algorithm annotations. |
| 163 | 31 | — | — | Native lines matched. |
| 164 | 0 | `pw_p164_i1.png` (8 OCR lines), `pw_p164_i2.png` (9 OCR lines), `pw_p164_i3.png` (12 OCR lines) | — | Corrected OCR spelling in implementation-shortfall example. |
| 165 | 0 | `pw_p165_i1.png` (11 OCR lines), `pw_p165_i2.png` (7 OCR lines), `pw_p165_i3.png` (10 OCR lines) | — | Corrected OCR heading. |
| 166 | 34 | — | — | Native lines matched. |
| 167 | 23 | `pw_p167_i1.png` (16 OCR lines) | — | Restored market-adjusted trading-cost equations. |
| 168 | 38 | — | — | Native lines matched. |
| 169 | 31 | — | — | Native lines matched. |
| 170 | 21 | `pw_p170_i1.png` (16 OCR lines), `pw_p170_i2.png` (59 OCR lines) | — | Native lines matched; screenshot/figure visually checked. |
| 171 | 37 | — | — | Native lines matched. |
| 172 | 23 | — | — | Native lines matched. |

## Source limitations and unresolved readings

- Page 30, `pw_p030_i2.png`: the HBSA drawback line ends at “and style attributes of each”; the source screenshot cuts off the remainder. The LaTeX marks this as cropped and does not invent the missing noun.
- Page 55, `pw_p055_i2.png`: the second convexity numerator extends beyond the screenshot’s right edge. The LaTeX marks the missing term as cropped.
- Page 104, `pw_p104_i1.png`: the source return formulas print `(1 + 2.5%)`, while page 103 states AUD appreciation of 0.25% and the source’s results (4.4513% and 4.7332%) use 0.25%. The LaTeX preserves the printed equation.
- Page 138, `pw_p138_i3.png`: the source states `(0.947797 − 0.934) × €10,000,000 = €128,940`, although the displayed inputs calculate to €137,970. The LaTeX preserves the source figure.
- Page 150, `pw_p150_i1.png`: the source says daily yield volatility is 150 bps, but calculates VaR with 0.015%; the source-unit mismatch is flagged in the LaTeX.

No other source text line was unreadable in the page and screenshot review. Small chart labels that are part of retained visuals are assessed in `pathway_retained_graphics.md`.

## Reproducibility and validation

The scoped correction scripts are in `extraction_codes/pdf/proofreading/`; `extraction_codes/rebuild.py` runs them in order after the initial extraction. The page audit is `audit_pathway.py`; its inventory and both OCR data sets are saved in `extraction_codes/pdf/ocr_data/`.

XeLaTeX compiled the corrected note successfully with `xelatex -interaction=nonstopmode -halt-on-error -output-directory=/tmp/cfa_pathway_lineproof_build "extracted_files/Pathway-Portfolio Management 笔记.tex"`. Build artifacts were kept outside `extracted_files`.
