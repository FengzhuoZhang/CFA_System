# Pathway PDF emphasis restoration

The source has no PDF highlight annotations. Red/orange text and bold lettering are encoded by page paint colors and vector glyph outlines; yellow and pale-red highlights are filled rectangles. This script maps those shapes to the selectable text layer by page geometry, then styles the corresponding LaTeX native text lines. The original text characters are preserved.

- Pages checked: 172; source text lines: 4,356.
- Styled native characters: 78,836 red, 2,640 orange, 2,298 blue, 41,189 bold, 21,051 yellow-backed, 111 pale-red-backed.
- Detected highlight rectangles: 879; pages with mapped emphasis: 165.
- LaTeX commands: `\textbf`, `\textcolor{red}`, `\textcolor{orange!85!yellow}`, `\textcolor{blue!60!black}`, `\colorbox{yellow!50}`, and `\colorbox{red!20}`. Long highlights are split into short boxes with `\allowbreak` to keep PDF line breaking usable.

## Page-level coverage

| Page | Red | Orange | Bold | Yellow-backed | Pale-red-backed |
|---:|---:|---:|---:|---:|---:|
| 1 | 488 | 0 | 127 | 0 | 0 |
| 2 | 953 | 83 | 375 | 0 | 0 |
| 3 | 903 | 0 | 153 | 0 | 0 |
| 4 | 863 | 0 | 256 | 0 | 0 |
| 5 | 481 | 0 | 85 | 0 | 0 |
| 6 | 631 | 0 | 110 | 0 | 0 |
| 7 | 1003 | 0 | 205 | 0 | 0 |
| 8 | 1016 | 0 | 193 | 0 | 0 |
| 9 | 885 | 0 | 299 | 0 | 0 |
| 10 | 1019 | 0 | 199 | 0 | 0 |
| 11 | 596 | 0 | 246 | 0 | 0 |
| 12 | 334 | 0 | 195 | 0 | 0 |
| 13 | 545 | 21 | 175 | 112 | 0 |
| 14 | 588 | 22 | 110 | 218 | 0 |
| 15 | 628 | 0 | 266 | 0 | 0 |
| 16 | 492 | 34 | 205 | 0 | 0 |
| 17 | 582 | 64 | 29 | 0 | 0 |
| 18 | 802 | 63 | 128 | 0 | 0 |
| 19 | 307 | 0 | 130 | 0 | 0 |
| 20 | 173 | 0 | 173 | 540 | 0 |
| 21 | 309 | 0 | 0 | 0 | 0 |
| 22 | 741 | 39 | 173 | 141 | 0 |
| 23 | 853 | 33 | 302 | 17 | 0 |
| 24 | 689 | 92 | 408 | 0 | 0 |
| 25 | 272 | 78 | 101 | 0 | 0 |
| 26 | 613 | 0 | 172 | 0 | 0 |
| 27 | 381 | 94 | 106 | 0 | 0 |
| 28 | 1090 | 101 | 325 | 0 | 0 |
| 29 | 269 | 0 | 65 | 0 | 0 |
| 30 | 290 | 0 | 13 | 0 | 0 |
| 31 | 644 | 43 | 407 | 0 | 0 |
| 32 | 1316 | 0 | 254 | 0 | 0 |
| 33 | 719 | 0 | 116 | 0 | 0 |
| 34 | 879 | 0 | 307 | 0 | 0 |
| 35 | 1059 | 52 | 536 | 0 | 0 |
| 36 | 850 | 0 | 606 | 0 | 0 |
| 37 | 750 | 34 | 211 | 0 | 0 |
| 39 | 590 | 0 | 272 | 0 | 0 |
| 40 | 729 | 0 | 279 | 0 | 0 |
| 41 | 496 | 0 | 249 | 0 | 0 |
| 42 | 963 | 90 | 658 | 0 | 0 |
| 43 | 405 | 174 | 474 | 0 | 0 |
| 44 | 458 | 0 | 52 | 0 | 0 |
| 45 | 330 | 0 | 160 | 0 | 0 |
| 46 | 675 | 0 | 282 | 0 | 0 |
| 47 | 1035 | 0 | 272 | 0 | 0 |
| 48 | 807 | 0 | 166 | 0 | 0 |
| 49 | 888 | 0 | 285 | 0 | 0 |
| 50 | 849 | 0 | 212 | 0 | 0 |
| 51 | 345 | 112 | 272 | 0 | 0 |
| 52 | 696 | 0 | 389 | 0 | 0 |
| 53 | 303 | 0 | 244 | 49 | 0 |
| 54 | 573 | 0 | 411 | 219 | 0 |
| 55 | 465 | 0 | 229 | 127 | 0 |
| 56 | 199 | 0 | 180 | 82 | 0 |
| 57 | 81 | 0 | 0 | 0 | 0 |
| 58 | 0 | 0 | 61 | 61 | 0 |
| 59 | 391 | 0 | 289 | 130 | 0 |
| 60 | 328 | 0 | 147 | 0 | 0 |
| 61 | 452 | 0 | 163 | 88 | 0 |
| 62 | 862 | 0 | 376 | 45 | 0 |
| 63 | 694 | 0 | 88 | 68 | 0 |
| 64 | 415 | 0 | 174 | 285 | 0 |
| 65 | 665 | 0 | 256 | 183 | 0 |
| 66 | 125 | 0 | 240 | 320 | 0 |
| 67 | 399 | 0 | 125 | 88 | 0 |
| 68 | 222 | 30 | 138 | 118 | 0 |
| 69 | 224 | 0 | 97 | 83 | 0 |
| 70 | 701 | 0 | 441 | 84 | 0 |
| 71 | 504 | 0 | 629 | 465 | 0 |
| 72 | 695 | 0 | 383 | 266 | 0 |
| 73 | 846 | 0 | 257 | 211 | 0 |
| 74 | 454 | 0 | 220 | 196 | 0 |
| 75 | 649 | 0 | 218 | 311 | 0 |
| 76 | 964 | 0 | 286 | 226 | 0 |
| 77 | 1030 | 0 | 381 | 0 | 0 |
| 78 | 941 | 0 | 241 | 0 | 0 |
| 79 | 592 | 0 | 202 | 433 | 0 |
| 80 | 713 | 0 | 133 | 143 | 0 |
| 81 | 575 | 0 | 287 | 209 | 0 |
| 82 | 300 | 0 | 289 | 338 | 0 |
| 83 | 392 | 50 | 334 | 259 | 0 |
| 84 | 219 | 28 | 270 | 382 | 0 |
| 85 | 135 | 62 | 465 | 371 | 0 |
| 86 | 558 | 16 | 177 | 25 | 0 |
| 87 | 223 | 14 | 68 | 43 | 0 |
| 88 | 99 | 5 | 30 | 30 | 0 |
| 89 | 188 | 5 | 207 | 139 | 0 |
| 90 | 286 | 220 | 459 | 79 | 0 |
| 91 | 4 | 207 | 316 | 157 | 0 |
| 92 | 204 | 0 | 87 | 17 | 0 |
| 94 | 71 | 20 | 201 | 115 | 0 |
| 95 | 515 | 26 | 612 | 0 | 0 |
| 96 | 473 | 0 | 236 | 59 | 0 |
| 97 | 265 | 0 | 167 | 97 | 0 |
| 99 | 227 | 0 | 0 | 206 | 0 |
| 100 | 481 | 0 | 129 | 0 | 0 |
| 101 | 460 | 0 | 579 | 112 | 0 |
| 102 | 170 | 0 | 31 | 0 | 0 |
| 104 | 272 | 0 | 135 | 216 | 0 |
| 105 | 588 | 0 | 376 | 341 | 0 |
| 106 | 297 | 0 | 365 | 332 | 0 |
| 107 | 80 | 0 | 213 | 135 | 0 |
| 108 | 180 | 0 | 281 | 112 | 0 |
| 109 | 114 | 0 | 114 | 59 | 0 |
| 110 | 543 | 0 | 428 | 302 | 0 |
| 111 | 280 | 0 | 351 | 71 | 0 |
| 112 | 484 | 0 | 691 | 573 | 0 |
| 113 | 51 | 0 | 140 | 138 | 0 |
| 114 | 480 | 0 | 343 | 115 | 0 |
| 115 | 325 | 0 | 401 | 351 | 0 |
| 116 | 197 | 0 | 255 | 129 | 0 |
| 117 | 373 | 0 | 551 | 437 | 0 |
| 118 | 435 | 0 | 366 | 442 | 0 |
| 119 | 232 | 0 | 175 | 70 | 0 |
| 120 | 252 | 0 | 186 | 99 | 0 |
| 121 | 60 | 0 | 8 | 8 | 0 |
| 122 | 280 | 0 | 345 | 432 | 0 |
| 123 | 438 | 0 | 636 | 270 | 26 |
| 124 | 590 | 0 | 269 | 253 | 85 |
| 125 | 244 | 0 | 69 | 17 | 0 |
| 126 | 566 | 0 | 148 | 185 | 0 |
| 127 | 387 | 0 | 167 | 253 | 0 |
| 128 | 113 | 0 | 152 | 230 | 0 |
| 129 | 333 | 0 | 204 | 175 | 0 |
| 130 | 275 | 0 | 55 | 246 | 0 |
| 131 | 425 | 0 | 54 | 0 | 0 |
| 132 | 287 | 0 | 40 | 0 | 0 |
| 133 | 0 | 0 | 0 | 251 | 0 |
| 134 | 412 | 0 | 165 | 92 | 0 |
| 135 | 332 | 20 | 179 | 255 | 0 |
| 136 | 560 | 0 | 149 | 235 | 0 |
| 137 | 124 | 26 | 75 | 0 | 0 |
| 138 | 25 | 0 | 6 | 132 | 0 |
| 139 | 280 | 0 | 127 | 112 | 0 |
| 141 | 187 | 0 | 63 | 204 | 0 |
| 142 | 387 | 0 | 63 | 359 | 0 |
| 143 | 620 | 0 | 97 | 114 | 0 |
| 144 | 520 | 0 | 101 | 0 | 0 |
| 145 | 606 | 0 | 164 | 0 | 0 |
| 146 | 520 | 0 | 164 | 172 | 0 |
| 147 | 599 | 0 | 349 | 145 | 0 |
| 148 | 392 | 0 | 260 | 0 | 0 |
| 149 | 230 | 0 | 106 | 0 | 0 |
| 150 | 520 | 0 | 180 | 82 | 0 |
| 151 | 327 | 0 | 52 | 0 | 0 |
| 152 | 429 | 0 | 345 | 523 | 0 |
| 153 | 682 | 0 | 474 | 153 | 0 |
| 154 | 728 | 0 | 506 | 352 | 0 |
| 155 | 298 | 0 | 466 | 285 | 0 |
| 156 | 4 | 0 | 4 | 0 | 0 |
| 157 | 54 | 0 | 94 | 41 | 0 |
| 158 | 794 | 168 | 812 | 282 | 0 |
| 159 | 754 | 91 | 281 | 111 | 0 |
| 160 | 301 | 82 | 681 | 434 | 0 |
| 161 | 524 | 24 | 542 | 247 | 0 |
| 162 | 749 | 54 | 476 | 0 | 0 |
| 163 | 550 | 21 | 491 | 224 | 0 |
| 166 | 395 | 0 | 544 | 486 | 0 |
| 167 | 297 | 0 | 200 | 274 | 0 |
| 168 | 644 | 0 | 223 | 16 | 0 |
| 169 | 217 | 130 | 438 | 148 | 0 |
| 170 | 235 | 112 | 217 | 81 | 0 |
| 171 | 623 | 0 | 544 | 558 | 0 |
| 172 | 125 | 0 | 697 | 745 | 0 |

## Embedded screenshot emphasis

The source has 200 embedded images. The earlier image proofreading pass transcribed 157 text-bearing screenshots as editable LaTeX and retained 43 genuine diagrams or charts as images. The initial screenshot style passes cover visually meaningful red, blue, green, orange, yellow, and bold emphasis on 40 source pages. A follow-up audit of all 21 previously unstyled screenshots on source pages 12–88 restored bold tables/equations, red option labels, and one italicized decision word on 11 more source pages; see `style_pathway_remaining_early.md`. In particular, yellow screenshot emphasis was restored on pages 38, 137, and 156. Red underlines under black words use `\textcolor{red}{\underline{\textcolor{black}{...}}}`; a few long red callout borders use short red-tinted boxes around the corresponding editable text.

The screenshot postprocessors are `style_pathway_screenshots.py`, `style_pathway_screenshots_more.py`, `style_pathway_screenshots_late.py`, `style_pathway_screenshots_finishing.py`, `style_pathway_screenshots_tail.py`, `style_pathway_early_screenshots.py`, `style_pathway_equation_screenshots.py`, `style_pathway_layout.py`, and `style_pathway_remaining_early.py`. They are page-scoped and idempotent; run them after `style_pathway.py`. The 43 retained figures keep their original pixels, including their own colors and labels. Decorative slide bullets and brand marks remain visual-only. Some screenshot transcriptions summarize an annotation or omit a slide heading, so styling follows the matching editable text rather than claiming exact graphic-border reproduction.

The Pathway TeX at this stage passed `check_note_style_text.py`: all proofread
text was unchanged after unwrapping presentation macros. XeLaTeX produced a
293-page temporary PDF with no errors or overfull boxes. The subsequent
page-scoped passes are recorded in `style_pathway_remaining_early.md` and
`style_pathway_late_gaps.md`; the final compiled PDF has 292 pages.
