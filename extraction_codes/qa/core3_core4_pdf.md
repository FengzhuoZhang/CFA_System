# Core 3 and Core 4 PDF proofreading record

Sources: `original_files/Core 3 Performance Measurement 笔记.pdf` (50 pages) and `original_files/Core 4 Derivatives and Risk Management 笔记.pdf` (61 pages). Targets: the matching files in `extracted_files/`.

## Method

- Compared every page’s native PDF text lines, in order, against its corresponding LaTeX page block. The comparison uses the same extraction and escaping logic as the conversion, so exact matches establish coverage of the extractable lines, including source typos. It does not by itself validate embedded screenshots.
- The reproducible native-line check is `extraction_codes/pdf/proofreading/verify_core34_native.py` (run with the project Python runtime containing `pypdf`).
- Visually reviewed all 50 embedded Core 3 images and all 86 Core 4 images. Text-only images were transcribed to LaTeX; 25 Core 4 images containing graphs, arrows, or diagrams remain as pictures, including the page 31 equity-swap cash-flow arrows restored in the later style pass. Numeric tables, formulas, and annotations were checked against the source image.
- Rebuilt both targets with XeLaTeX and reran the native-line audit after corrections. The audit found zero missing, added, or reordered native lines on all 111 pages.
- Scoped, idempotent corrections are in `extraction_codes/pdf/proofreading/proofread_core3_lines.py` and `proofread_core4_lines.py`. Run Core 3 after `proofread_core123_tables.py`; run Core 4 after `fix_core4_fx.py`.

## Core 3 — page by page

| Source page | Native lines | Image IDs | Visual result / corrections |
|---:|---:|---|---|
| 1 | 36/36, exact | — | Native text checked; no embedded image. |
| 2 | 38/38, exact | — | Native text checked; no embedded image. |
| 3 | 13/13, exact | 1, 2, 3 | Embedded screenshot checked against LaTeX. |
| 4 | 4/4, exact | 4, 5, 6 | Embedded screenshot checked against LaTeX. |
| 5 | 7/7, exact | 7, 8, 9 | Embedded screenshot checked against LaTeX. |
| 6 | 22/22, exact | 10, 11 | Embedded screenshot checked against LaTeX. |
| 7 | 35/35, exact | 12 | Embedded screenshot checked against LaTeX. |
| 8 | 25/25, exact | 13 | Bond attribution table and numeric cells visually checked. |
| 9 | 31/31, exact | 14 | Duration attribution example visually checked. |
| 10 | 29/29, exact | 15 | Embedded screenshot checked against LaTeX. |
| 11 | 29/29, exact | 16 | Embedded screenshot checked against LaTeX. |
| 12 | 0/0, exact | 17, 18, 19 | Embedded screenshot checked against LaTeX. |
| 13 | 18/18, exact | 20, 21 | Image 21: removed an OCR symbol before “Extension”; image 20 also checked. |
| 14 | 27/27, exact | 22 | Embedded screenshot checked against LaTeX. |
| 15 | 42/42, exact | — | Native text checked; no embedded image. |
| 16 | 30/30, exact | — | Native text checked; no embedded image. |
| 17 | 17/17, exact | 23, 24 | Embedded screenshot checked against LaTeX. |
| 18 | 41/41, exact | — | Native text checked; no embedded image. |
| 19 | 42/42, exact | — | Native text checked; no embedded image. |
| 20 | 38/38, exact | — | Native text checked; no embedded image. |
| 21 | 29/29, exact | 25, 26, 27, 28 | Embedded screenshot checked against LaTeX. |
| 22 | 31/31, exact | 29, 30 | Embedded screenshot checked against LaTeX. |
| 23 | 22/22, exact | 31, 32 | Embedded screenshot checked against LaTeX. |
| 24 | 26/26, exact | 33 | Drawdown table and equations visually checked. |
| 25 | 41/41, exact | — | Native text checked; no embedded image. |
| 26 | 45/45, exact | — | Native text checked; no embedded image. |
| 27 | 38/38, exact | — | Native text checked; no embedded image. |
| 28 | 40/40, exact | — | Native text checked; no embedded image. |
| 29 | 40/40, exact | — | Native text checked; no embedded image. |
| 30 | 41/41, exact | — | Native text checked; no embedded image. |
| 31 | 40/40, exact | — | Native text checked; no embedded image. |
| 32 | 42/42, exact | — | Native text checked; no embedded image. |
| 33 | 24/24, exact | 34 | Fee table cells and footnotes visually checked. |
| 34 | 37/37, exact | — | Native text checked; no embedded image. |
| 35 | 40/40, exact | — | Native text checked; no embedded image. |
| 36 | 39/39, exact | — | Native text checked; no embedded image. |
| 37 | 38/38, exact | 35 | Embedded screenshot checked against LaTeX. |
| 38 | 14/14, exact | 36, 37, 38 | Embedded screenshot checked against LaTeX. |
| 39 | 8/8, exact | 39, 40, 41 | Embedded screenshot checked against LaTeX. |
| 40 | 27/27, exact | 42 | Image 42: replaced garbled OCR with the Modified Dietz / modified IRR worked answer, including 0.51%. |
| 41 | 45/45, exact | — | Native text checked; no embedded image. |
| 42 | 7/7, exact | 43, 44 | Composite return tables and equations visually checked. |
| 43 | 5/5, exact | 45, 46, 47 | Composite return tables and equations visually checked. |
| 44 | 45/45, exact | — | Native text checked; no embedded image. |
| 45 | 43/43, exact | — | Native text checked; no embedded image. |
| 46 | 44/44, exact | — | Native text checked; no embedded image. |
| 47 | 46/46, exact | — | Native text checked; no embedded image. |
| 48 | 32/32, exact | 48 | Embedded screenshot checked against LaTeX. |
| 49 | 35/35, exact | 49, 50 | Formula screenshots and values visually checked. |
| 50 | 35/35, exact | — | Native text checked; no embedded image. |

## Core 4 — page by page

| Source page | Native lines | Image IDs | Visual result / corrections |
|---:|---:|---|---|
| 1 | 13/13, exact | 1, 2 | Embedded screenshot or figure checked against LaTeX. |
| 2 | 16/16, exact | 1 | Embedded screenshot or figure checked against LaTeX. |
| 3 | 14/14, exact | 1, 2 | Embedded screenshot or figure checked against LaTeX. |
| 4 | 17/17, exact | 1, 2 | Embedded screenshot or figure checked against LaTeX. |
| 5 | 22/22, exact | 1 | Embedded screenshot or figure checked against LaTeX. |
| 6 | 29/29, exact | 1 | Embedded screenshot or figure checked against LaTeX. |
| 7 | 28/28, exact | 1 | Embedded screenshot or figure checked against LaTeX. |
| 8 | 16/16, exact | 1, 2, 3 | Embedded screenshot or figure checked against LaTeX. |
| 9 | 13/13, exact | 1, 2 | Embedded screenshot or figure checked against LaTeX. |
| 10 | 17/17, exact | 1, 2 | Embedded screenshot or figure checked against LaTeX. |
| 11 | 29/29, exact | 1 | Embedded screenshot or figure checked against LaTeX. |
| 12 | 23/23, exact | 1 | Embedded screenshot or figure checked against LaTeX. |
| 13 | 16/16, exact | 1 | Embedded screenshot or figure checked against LaTeX. |
| 14 | 23/23, exact | 1 | Embedded screenshot or figure checked against LaTeX. |
| 15 | 14/14, exact | 1, 2, 3, 4 | Embedded screenshot or figure checked against LaTeX. |
| 16 | 37/37, exact | — | Native text checked; no embedded image. |
| 17 | 27/27, exact | 1 | Corrected insurance/overall and sentence punctuation in the screenshot. |
| 18 | 34/34, exact | 1 | Embedded screenshot or figure checked against LaTeX. |
| 19 | 18/18, exact | 1, 2, 3 | Restored 8 native text lines swallowed by an earlier table replacement; checked realized-volatility table wording. |
| 20 | 27/27, exact | — | Native text checked; no embedded image. |
| 21 | 11/11, exact | 1 | Embedded screenshot or figure checked against LaTeX. |
| 22 | 22/22, exact | 1, 2 | Embedded screenshot or figure checked against LaTeX. |
| 23 | 29/29, exact | 1 | Embedded screenshot or figure checked against LaTeX. |
| 24 | 35/35, exact | 1 | Embedded screenshot or figure checked against LaTeX. |
| 25 | 24/24, exact | 1, 2 | Removed checkbox OCR artifact. |
| 26 | 24/24, exact | 1 | Corrected FRA worked example to $14,154 and its calculation. |
| 27 | 26/26, exact | 1 | Corrected million and division in the 150-contract example. |
| 28 | 29/29, exact | 1 | Embedded screenshot or figure checked against LaTeX. |
| 29 | 32/32, exact | 1, 2 | Restored BPV subscripts and formulas. |
| 30 | 8/8, exact | 1, 2, 3, 4, 5 | Restored BPV hedge-ratio equations across three text images. |
| 31 | 26/26, exact | 1, 2 | Reconstructed the four numbered diagram notes in source order. |
| 32 | 27/27, exact | 1 | Restored missing parenthesis. |
| 33 | 21/21, exact | 1, 2, 3 | Embedded screenshot or figure checked against LaTeX. |
| 34 | 29/29, exact | 1 | Corrected Nf<0 OCR. |
| 35 | 8/8, exact | 1, 2, 3 | Corrected asset-allocation futures example and formulas. |
| 36 | 1/1, exact | 1, 2, 3 | Corrected asset-allocation futures quantities, including 97 midcap contracts. |
| 37 | 26/26, exact | 1 | Reconstructed sequential equity swaps and notes; see source ambiguity below. |
| 38 | 30/30, exact | — | Native text checked; no embedded image. |
| 39 | 16/16, exact | 1 | Removed stray slide-page-number OCR artifact. |
| 40 | 9/9, exact | 1, 2 | Embedded screenshot or figure checked against LaTeX. |
| 41 | 32/32, exact | 1 | Embedded screenshot or figure checked against LaTeX. |
| 42 | 35/35, exact | — | Native text checked; no embedded image. |
| 43 | 31/31, exact | 1 | Reconstructed the 3×3 volatility hedge table. |
| 44 | 21/21, exact | 1, 2 | Restored variance-swap squared terms and payouts $112,963 and $95,000. |
| 45 | 32/32, exact | 1, 2 | Embedded screenshot or figure checked against LaTeX. |
| 46 | 32/32, exact | 1, 2 | Embedded screenshot or figure checked against LaTeX. |
| 47 | 23/23, exact | 1 | Transcribed FX swap example, spot/forward-point table, and marginal notes. |
| 48 | 28/28, exact | 1 | Embedded screenshot or figure checked against LaTeX. |
| 49 | 17/17, exact | 1, 2 | Embedded screenshot or figure checked against LaTeX. |
| 50 | 29/29, exact | 1 | Restored GBP put option C beneath overlapping red mark and Chinese annotations. |
| 51 | 37/37, exact | — | Native text checked; no embedded image. |
| 52 | 34/34, exact | 1 | Embedded screenshot or figure checked against LaTeX. |
| 53 | 37/37, exact | — | Native text checked; no embedded image. |
| 54 | 39/39, exact | — | Native text checked; no embedded image. |
| 55 | 33/33, exact | 1 | Restored left-to-right currency-risk spectrum and tactical note. |
| 56 | 38/38, exact | — | Native text checked; no embedded image. |
| 57 | 34/34, exact | 1 | Embedded screenshot or figure checked against LaTeX. |
| 58 | 36/36, exact | 1 | Embedded screenshot or figure checked against LaTeX. |
| 59 | 13/13, exact | 1, 2, 3 | Restored CHF/GBP return regression symbols and subscripts. |
| 60 | 27/27, exact | 1 | Corrected β=1.35, 135% hedge, and CHF1,350,000 position. |
| 61 | 9/9, exact | 1 | Corrected BRL12,000 ÷ 5.5300 = USD2,169.98. |

## Source ambiguities and remaining limits

- Core 4 page 37 labels two successive positions “Equity swap 1” and later says “BS decides” in a scenario about BJ. These appear to be source wording inconsistencies. The transcription preserves the source text.
- Core 4 page 40 includes a hand-drawn arrow/position diagram with some small handwriting too faint for a reliable line-by-line text transcription. The visual remains in `pictures/c4_p040_i2.png`. No extractable native lines were omitted.
- Core 4 page 50 option C is partly crossed by a red annotation. Its visible letters and the answer context support “GBP put”; this reading is recorded in the LaTeX.
- Apart from the page 40 handwriting and the page 50 overlap noted above, no source text lines remained unreadable in these two PDFs.

## Verification

- Native line audit: Core 3, 50/50 pages exact; Core 4, 61/61 pages exact.
- XeLaTeX: both targets compile with `-interaction=nonstopmode -halt-on-error`.
