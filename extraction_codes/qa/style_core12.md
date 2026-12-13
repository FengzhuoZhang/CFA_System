# Core 1 and Core 2 note style audit

## Sources and method

- Sources: `original_files/Core 1 Asset Allocation 笔记.pdf` (48 pages) and `original_files/Core 2 Portfolio Construction 笔记.pdf` (111 pages).
- Targets: the corresponding files in `extracted_files/`.
- Reproducible postprocessor: `extraction_codes/pdf/proofreading/style_core12.py`. Run it after `line_proof_core12.py`. It is idempotent and needs `pdfplumber` plus the existing Poppler utilities.
- The PDFs have no usable Highlight annotations. Yellow emphasis is a drawn rectangle with RGB `(1, 1, 0.4902)`; red text is approximately `(0.8627, 0.1765, 0.1176)`. Visually bold English runs use black `(0, 0, 0)` despite their `SourceSansPro-Regular` font label; ordinary text is dark gray. Chinese semibold/medium font names provide a second bold signal.
- The native text layer is aligned character by character with the previously extracted text. The postprocessor inserts `\textbf`, `\textcolor`, and short `\colorbox{yellow!50}` fragments. The latter allow line wrapping. Table screenshots use `\cellcolor` to retain orange/yellow cell fills. Source visuals already retained as PNGs keep their own colors.

## Native selectable text coverage

| Note | Aligned source characters | Yellow characters applied / source | Red characters applied / source | Bold characters applied / source | Yellow rectangles |
| --- | ---: | ---: | ---: | ---: | ---: |
| Core 1 | 53,560 / 54,490 (98.3%) | 10,362 / 10,534 | 16,501 / 16,742 | 13,545 / 13,751 | 540 |
| Core 2 | 126,445 / 129,406 (97.7%) | 15,492 / 15,990 | 36,863 / 37,916 | 20,149 / 20,720 | 831 |

Core 2 also contains 740 orange, 66 blue, and 27 green native text characters mapped to matching `\textcolor` macros. Core 1 did not have these additional native colors.

The only page below 75% alignment is Core 2 source page 77 (302 / 433 characters). `pdfplumber` interleaves its four table columns differently from Poppler; the table itself is black. The red bottom-line phrase “Budget stabilization funds（第一流动）” is aligned and styled.

## Embedded screenshot review

- Core 1: 15 of the 16 numbered text-image blocks have red emphasis restored. Image 46 has no colored emphasis and its bold table headings were already in TeX. Three hand-transcribed strategic/case-study screenshots (source images 41–43) now carry their red/orange phrases. Source image 17 has all five red yield-curve values, and image 18 has its red display equation. The final audit also styled the five entirely red, bold formula-only screenshots (images 20–24), three orange formulas (images 38–40), the red phrase in image 29, and the orange formula in image 44. Image 44's generated equation caption was replaced by its exact red source heading, “The objective function:”. The remaining source visuals retain their embedded colors.
- Core 2: 20 numbered text-image blocks with visible red text or orange/yellow table fills were reviewed and styled initially. These include fixed-income approaches (image 2), bond inputs (image 12), liability types (image 16), pension and sovereign-fund tables (images 88–100), and trade tables (images 119, 121, 124). The final audit added the dark-red return decomposition (image 6), the multicolor levered-return equation (image 14), seven blue bold life-stage labels and eleven blue phrases (image 47), 26 orange Example/Answer/Solution badges, and the red transaction-cost formulas (images 120 and 123). It also styled red formula-only screenshots 101, 109, 111, 113; bold fund labels and worked-answer cells; question verbs; and red boxed case facts. Twenty-two graphical source images remain as pictures with their original styling.
- A rendered-page detail check added bold to all eight labels and eight values in Core 2 image 58's balance sheet, plus eight red legend terms in images 101, 109, and 111. These are scoped in the fifth, idempotent postprocessor stage.
- In Core 2 image 2, the source has an orange approach column, white/orange header, progressively stronger yellow data rows, red risk-factor text, and bold red “duration”. The TeX now reproduces these. Three pre-existing paraphrases were corrected to the source wording: “Modest outperformance (20 bps to 30 bps) Low active risk”, “Primary factors matched (in particular, duration)”, and “Risk factors deviation”.
- Core 2 source images 90–91 have small blue annotation overlays that were omitted from the earlier table transcription; there is no exact matching TeX span for them. Image 94's red Chinese notes are represented by a summarized Chinese note in TeX; that summary is colored red. These remain transcription-fidelity limits, not style-extraction failures in the native text.
- The final audit restored five exact orange source badges omitted by the first transcription. On source page 55, image 58 gained `\noindent Example\par` after its image heading and image 61 gained `\noindent Example-Answer\par`. Images 110 (page 91), 112 (page 92), and 114 (page 93) each gained `\noindent Answer\par` immediately before their worked answers. The text-identity checker accepts precisely these source corrections and Core 1's image-44 caption replacement.
- Core 2 image 14 contains small yellow fills behind variables within a display equation. Its red/blue/green text has been restored, but the math fills were not boxed because inserting text-mode `\colorbox` into the formula changes its structure and legibility. Red rectangular outlines around facts in images 92 and 116 are represented by red text, which preserves the visual emphasis without drawing a rectangular border. Image 122's existing worked-example transcription paraphrases some source wording; this style pass did not alter those phrases.

## Validation

- `xelatex -halt-on-error -interaction=nonstopmode` succeeds for both notes, producing 69 and 170 page PDFs in `extracted_files/`. Rendered checks of Core 1 page 34 and Core 2 pages 17, 49, 82, 91, 101, and 103 show the styled text and equations without clipping. Core 1's image-44 heading and equation stay together on one output page. Only the pre-existing small overfull-box warnings remain (Core 1 vbox 1.79 pt; Core 2 hbox 4.71 pt and vbox 8.88 pt).
- A temporary replay starting with the Git HEAD TeX files, then running all five postprocessing stages in `style_core12.py`, reproduced both edited TeX files byte for byte. All five notes passed the text audit afterward.
- `extraction_codes/qa/check_note_style_text.py` passes all five notes. Its
  Core 1/2 baseline accepts the source-label corrections and three Core 2
  image-2 wording corrections listed above.
