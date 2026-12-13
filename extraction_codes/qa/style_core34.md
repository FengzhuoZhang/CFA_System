# Core 3 and Core 4 note styling audit

The reproducible base pass is `extraction_codes/pdf/proofreading/style_core34.py`. It decorates the existing proofread LaTeX and is idempotent: the `% source-style-pass: coreN` marker prevents a second pass from nesting styles. Source glyphs and filled rectangles are read from the original note PDFs with `pdfplumber`; embedded-image OCR geometry is cached in `extraction_codes/pdf/ocr_data/c3_style_chars.jsonl` and `c4_style_chars.jsonl` (regenerable with `vision_chars_jsonl.swift`). The detailed page and image counts are in `style_core34_data.json`.

## Native PDF text

The source PDFs have no highlight annotations. They encode red/orange/blue/green as text fill colors, yellow as filled rectangles behind glyphs, and much bold English as black overdrawn glyphs using a font still named `SourceSansPro-Regular`. The pass aligns source characters to the existing TeX lines, then uses `\textbf`, `\textcolor`, and short, breakable `\colorbox{yellow!50}` runs. Core 4's proofread Chinese radical substitutions are normalized for matching while the text remains unchanged.

| Note | Source pages | Matched native glyphs | Styled native lines | Bold chars | Red chars | Yellow chars | Other colored chars |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Core 3 | 50 | 59,210 / 59,550 (99.43%) | 1,187 | 14,997 | 14,259 | 12,044 | 448 orange |
| Core 4 | 61 | 58,846 / 58,868 (99.96%) | 1,190 | 15,042 | 17,226 | 11,165 | 109 orange, 117 blue, 40 green |

The 340 unmatched Core 3 and 22 unmatched Core 4 characters are extraction-order or OCR mapping ambiguities; no source text was replaced to force a style match. All native TeX lines themselves were found. The pass detected 664 Core 3 and 503 Core 4 yellow background rectangles that overlap mapped glyphs.

## Text-bearing screenshots

- Core 3: two blocks remain as ordinary OCR text (`img-020.png` and `img-023.png`); 611 / 625 OCR characters matched their screenshot geometry, and the reliably mapped red text was styled. Other structured screenshot tables are covered by the separate `style_core3_screenshot_tables.py`, `style_core3_bond_table.py`, and `style_core3_late_screenshots.py` passes. Those scripts document the few proofreading corrections made while reviewing screenshots.
- Core 4: the pass reviews all 55 remaining embedded-material blocks. It adds source color to ordinary OCR lines, 617 securely matched characters in 21 previously rewritten screenshot blocks, ten wholly red formula images, and selected mixed-color formulas and captions. Seven formerly replaced table pages (source pages 18, 19, 23, 28, 30, 36, 37) received hand-checked yellow/orange/red/bold formatting. Formula and table overrides were matched exactly; the report records no missing manual replacement.
- Raster OCR cannot infer bold stroke weight consistently across screenshot resolutions. Bold was applied by visual review to the structured tables and prominent phrases; remaining paraphrased image content retains its proofread text without a speculative weight change. The Core 4 `c4_p031_i2.png` equity-swap cash-flow diagram is now retained as a figure alongside its editable prose transcription.

The final gap audit is implemented as the separate idempotent `style_core34_screenshot_gaps.py` pass. Core 3 source images 1–8 gained the attribution headings, table headers, and equation emphasis; image 30 gained green UC/DC results; image 47 gained bold dispersion data; and images 34, 35, and 38 gained visually confirmed red/bold explanations. The eight five-column attribution tables use `\resizebox{\linewidth}{!}{...}` so their styled headers remain within the text width. Core 4 source page 34 gained the blue/red equity-risk example, page 43 the blue/red volatility-strategy table, page 49 highlighted numeric cells, and page 50 the red option example. These are style-only wrappers over the existing proofread text, and the pass leaves the retained Core 4 page-31 diagram intact.

## Validation

`python3 extraction_codes/qa/check_note_style_text.py` passes all five notes after the separately documented screenshot proofreading corrections. At the base-pass stage, XeLaTeX compiled Core 3 and Core 4 into 80-page and 114-page PDFs with no errors or overfull boxes. The builds used temporary output directories `/tmp/cfa_style_core3` and `/tmp/cfa_style_core4`; rendered samples of Core 4 source pages 19, 23, 28, 49, and 60 were inspected for legibility and table overflow.

After the final gap pass, the text-preservation checker still passed; fresh Core 3 and Core 4 XeLaTeX builds again had zero overfull boxes. The final Core 3 PDF has 81 pages and was copied to `extracted_files/Core 3 Performance Measurement 笔记.pdf`.
