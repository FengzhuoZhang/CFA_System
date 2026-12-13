# Core 1 and Core 2 PDF proofreading record

The selectable PDF text layer was compared **line by line, in page order**, to the native-text group under each `Source page N` marker using `python3 extraction_codes/qa/check_core12_native.py`. The result was **zero discrepancies** across 48 Core 1 pages and 111 Core 2 pages. This comparison checks exact PDF text extraction, including formulas that are selectable text. It does not infer corrections to typos authored in the source PDF.

Each embedded source image was opened and compared visually with its LaTeX transcription, formula, or retained diagram. There are 51 Core 1 and 124 Core 2 embedded image objects. Core 2 page 26 images 22–23 together form a shaded H/M data table, which is transcribed as LaTeX; Core 2 image 95 is a blank overlay and has no text. Diagrams and plots remain in `pictures`.

The corrected files compiled with XeLaTeX. The proofreading corrections are reproducible with `extraction_codes/pdf/proofreading/line_proof_core12.py`, which is invoked by `extraction_codes/rebuild.py` after the initial table pass.

## Source ambiguities

- Core 1 page 26, factor VCV matrix: the source places `Cov(F1,F2)` in the `F1,F3` cell; the LaTeX uses the symmetric `Cov(F1,F3)`. The source also prints doubled plus signs in nearby factor formulas; the LaTeX uses one plus.
- Core 1 page 34 objective-function image shows both `0.005 λ σ²` and `0.5 λ σ²` without resolving the difference. Both are retained.
- No source line remained unreadable after inspecting the embedded images. Core 2 image 95 contains no visible text.

## Core 1: Core 1 Asset Allocation 笔记

| PDF page | Selectable text lines matched | Embedded images visually checked | Correction / note |
| ---: | ---: | :--- | :--- |
| 1 | 34 | — | — |
| 2 | 40 | — | — |
| 3 | 40 | — | — |
| 4 | 27 | 1 | restored table wording |
| 5 | 23 | 2 | restored table wording |
| 6 | 29 | 3 | restored table wording |
| 7 | 16 | 4, 5 | — |
| 8 | 3 | 6, 7, 8 | restored cycle-table wording |
| 9 | 3 | 9, 10, 11 | restored cycle-table wording |
| 10 | 21 | 12 | cycle-summary wording checked |
| 11 | 8 | 13, 14, 15 | inflation-table wording |
| 12 | 34 | 16 | — |
| 13 | 20 | 17, 18 | yield-curve heading |
| 14 | 41 | — | — |
| 15 | 41 | — | — |
| 16 | 39 | — | — |
| 17 | 29 | 19 | — |
| 18 | 33 | 20, 21 | — |
| 19 | 31 | 22, 23, 24 | — |
| 20 | 37 | — | — |
| 21 | 40 | 25, 26 | — |
| 22 | 39 | — | — |
| 23 | 31 | 27, 28 | checked and fitted exchange-rate matrix |
| 24 | 40 | — | — |
| 25 | 10 | 29, 30, 31 | restored formula introduction |
| 26 | 10 | 32, 33, 34 | restored formula introduction |
| 27 | 30 | 35, 36 | — |
| 28 | 38 | — | — |
| 29 | 38 | — | — |
| 30 | 30 | 37 | — |
| 31 | 41 | — | — |
| 32 | 29 | 38, 39, 40 | — |
| 33 | 6 | 41, 42, 43 | — |
| 34 | 34 | 44 | — |
| 35 | 24 | 45 | — |
| 36 | 43 | — | — |
| 37 | 37 | — | — |
| 38 | 30 | 46 | — |
| 39 | 36 | 47 | — |
| 40 | 30 | 48 | — |
| 41 | 40 | — | — |
| 42 | 39 | — | — |
| 43 | 31 | 49, 50, 51 | — |
| 44 | 40 | — | — |
| 45 | 40 | — | — |
| 46 | 44 | — | — |
| 47 | 38 | — | — |
| 48 | 22 | — | — |

## Core 2: Core 2 Portfolio Construction 笔记

| PDF page | Selectable text lines matched | Embedded images visually checked | Correction / note |
| ---: | ---: | :--- | :--- |
| 1 | 37 | — | — |
| 2 | 42 | — | — |
| 3 | 38 | — | — |
| 4 | 42 | — | — |
| 5 | 43 | — | — |
| 6 | 37 | — | — |
| 7 | 40 | — | — |
| 8 | 45 | — | — |
| 9 | 40 | — | — |
| 10 | 37 | 1 | restored HHI explanatory text |
| 11 | 40 | — | — |
| 12 | 40 | — | — |
| 13 | 36 | 2 | — |
| 14 | 40 | 3 | — |
| 15 | 36 | 4, 5 | — |
| 16 | 39 | — | — |
| 17 | 29 | 6, 7 | replaced garbled bond-return OCR |
| 18 | 35 | 8, 9, 10 | — |
| 19 | 18 | 11, 12, 13 | repaired squared terms and calculation prose |
| 20 | 40 | 14 | — |
| 21 | 39 | 15 | — |
| 22 | 24 | 16 | — |
| 23 | 28 | 17, 18 | — |
| 24 | 34 | 19, 20 | — |
| 25 | 31 | 21 | — |
| 26 | 27 | 22, 23 | images 22–23 transcribed as LaTeX table |
| 27 | 38 | — | — |
| 28 | 22 | 24, 25 | — |
| 29 | 30 | 26 | — |
| 30 | 30 | 27 | — |
| 31 | 43 | — | — |
| 32 | 32 | 28 | — |
| 33 | 37 | 29, 30 | — |
| 34 | 42 | — | — |
| 35 | 44 | — | — |
| 36 | 43 | — | — |
| 37 | 33 | — | — |
| 38 | 19 | 31, 32 | — |
| 39 | 15 | 33, 34 | clarified purchasing-power header |
| 40 | 31 | 35 | — |
| 41 | 31 | 36, 37 | — |
| 42 | 23 | 38, 39 | repaired distribution formula and source wording |
| 43 | 43 | — | — |
| 44 | 38 | — | — |
| 45 | 36 | — | — |
| 46 | 21 | 40, 41 | — |
| 47 | 22 | 42 | — |
| 48 | 3 | 43, 44, 45, 46 | — |
| 49 | 19 | 47, 48 | removed stray OCR |
| 50 | 10 | 49, 50 | — |
| 51 | 26 | 51 | — |
| 52 | 10 | 52, 53, 54 | — |
| 53 | 16 | 55, 56, 57 | corrected numbered list item |
| 54 | 31 | — | — |
| 55 | 0 | 58, 59, 60, 61 | — |
| 56 | 7 | 62, 63 | — |
| 57 | 1 | 64, 65, 66, 67 | — |
| 58 | 2 | 68, 69, 70, 71 | repaired tax-example exponents |
| 59 | 18 | 72, 73 | repaired tax-example exponent |
| 60 | 18 | 74, 75 | replaced tax-drag formula and calculation |
| 61 | 32 | 76 | repaired deferred-tax calculation |
| 62 | 6 | 77, 78, 79, 80 | restored inflation-adjusted formulas |
| 63 | 7 | 81, 82, 83 | replaced garbled multirate formula and its explanations |
| 64 | 22 | 84, 85 | repaired worked formula and totals |
| 65 | 39 | — | — |
| 66 | 32 | — | — |
| 67 | 29 | 86 | — |
| 68 | 36 | — | — |
| 69 | 26 | — | — |
| 70 | 25 | 87 | — |
| 71 | 32 | 88 | — |
| 72 | 29 | 89 | — |
| 73 | 42 | — | — |
| 74 | 7 | 90, 91 | restored source annotations |
| 75 | 20 | 92, 93 | restored pension example |
| 76 | 38 | — | — |
| 77 | 22 | 94, 95 | image 95 blank overlay; image 94 table checked |
| 78 | 18 | 96, 97 | — |
| 79 | 18 | 98, 99 | — |
| 80 | 27 | 100 | — |
| 81 | 39 | — | — |
| 82 | 33 | 101 | replaced garbled spending rule |
| 83 | 43 | — | — |
| 84 | 28 | 102 | corrected Ivy/CIO OCR |
| 85 | 0 | 103, 104, 105, 106 | corrected Ivy/CIO OCR |
| 86 | 32 | 107 | corrected CIO OCR |
| 87 | 36 | — | — |
| 88 | 32 | 108 | — |
| 89 | 42 | — | — |
| 90 | 41 | — | — |
| 91 | 6 | 109, 110 | repaired bank example |
| 92 | 5 | 111, 112, 113 | repaired duration example |
| 93 | 1 | 114, 115, 116 | repaired volatility example |
| 94 | 26 | 117 | — |
| 95 | 24 | 118 | — |
| 96 | 37 | — | — |
| 97 | 37 | — | — |
| 98 | 39 | — | — |
| 99 | 38 | — | — |
| 100 | 29 | 119 | — |
| 101 | 25 | 120, 121 | repaired effective-spread equation |
| 102 | 35 | — | — |
| 103 | 15 | 122, 123, 124 | repaired implementation-shortfall example |
| 104 | 41 | — | — |
| 105 | 40 | — | — |
| 106 | 42 | — | — |
| 107 | 46 | — | — |
| 108 | 40 | — | — |
| 109 | 39 | — | — |
| 110 | 40 | — | — |
| 111 | 19 | — | — |
