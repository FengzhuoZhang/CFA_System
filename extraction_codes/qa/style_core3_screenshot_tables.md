# Core 3 structured screenshot style review

Postprocessor: `extraction_codes/pdf/proofreading/style_core3_screenshot_tables.py`. It runs after the Core 3 native-text style pass and is idempotent. Its reviewed source images are `img-011.png` and `img-014.png` through `img-019.png` (numbered source images 12 and 15–20). It does not touch source image 13 or the later Core 3 screenshots handled by other postprocessors.

| Source image | PDF source page | Restored emphasis |
| --- | ---: | --- |
| 12 | 7 | Orange “Example”; bold factor-tilt, selection, and active-return summary labels. |
| 15 | 10 | Orange “Example”; bold total-row label. |
| 16 | 11 | Red position, tracking-risk, relative-allocation/selection, factor, and total-risk phrases in all three rows. |
| 17 | 12 | Orange “Example”; red “hires two managers”; bold group and total rows; italic asset-class subrows. |
| 18–19 | 12 | Orange “Example”; red “macro”; bold/italic table typography; pale-green manager group rows. |
| 20 | 13 | Orange “Example”; red “micro”; bold/italic table typography; pale-green asset-class subrows. |

The prior transcription of image 17 paraphrased the highlighted source phrase; the postprocessor restores the source's “hires two managers” wording. Image 16's two absolute-risk cells now read “total risk and specific risk,” matching the screenshot. Six “Example” badges that were previously omitted are also transcribed. These are the only text changes beyond style macros in this subset and must be accepted by the text-fidelity checker.

Validation: the script was first run on `/tmp/cfa_core3_screenshot_test.tex`, was idempotent on a second pass, and compiled with XeLaTeX to an 80-page PDF. Rendered pages 16–18 show legible red phrases, orange badges, bold/italic table text, and green row fills without clipping. The temp compile has small overfull warnings (0.58 pt vbox; 1.87 and 8.30 pt hboxes). The script was then applied to the current Core 3 TeX file.
