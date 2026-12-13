# Pathway remaining screenshot audit, source pages 12–88

I inspected every text-bearing embedded image on the previously unstyled pages in this range at native image resolution: 21 images on source pages 12, 20, 33, 34, 43, 44, 53, 55, 60, 64, 65, 66, 71, 87, and 88. I compared their visible words and emphasis against the corresponding editable LaTeX blocks, not the retained chart images.

| Source page | Image(s) | Finding and action |
|---:|---|---|
| 12 | `pw_p012_i1.png` | Bold column and left-column table labels restored. |
| 20 | `pw_p020_i1.png` | Black prose/equations; red square bullets are decorative. |
| 33–34 | `pw_p033_i1.png`, `pw_p033_i2.png`, `pw_p034_i1.png`, `pw_p034_i2.png` | Bold displayed equations restored; data-table body is ordinary weight. |
| 43–44 | `pw_p043_i1.png`, `pw_p044_i1.png` | Bold title was already present; bold building-block phrases and framework table headings/labels restored. |
| 53 | `pw_p053_i1.png`, `pw_p053_i2.png` | Bold portfolio table headings and metric labels restored; solution slide uses ordinary black prose. |
| 55 | `pw_p055_i1.png`, `pw_p055_i2.png` | Bold convexity equations restored. The second source image is clipped at its right edge, as recorded in the earlier text proofread. |
| 60 | `pw_p060_i1.png` | Black formula/prose; red list numbers are decorative. |
| 64–66 | `pw_p064_i1.png`, `pw_p065_i1.png`, `pw_p066_i1.png`, `pw_p066_i2.png` | Bold comparison headings and futures/swap BPV equations restored. Other source red marks are bullet symbols. |
| 71 | `pw_p071_i1.png` | Standard black equation, no distinct color or bold emphasis. |
| 87–88 | `pw_p087_i1.png`, `pw_p088_i1.png`, `pw_p088_i2.png` | Page 87 has red bullet symbols only. Page 88's italic decision word, red A/B/C labels, and bold answer label restored. |

There were no yellow text highlights in these 21 images. The remaining red ink in this range consists of slide bullets, numbering, or a checkmark, rather than highlighted words. `style_pathway_remaining_early.py` is page-scoped and idempotent; it adds 40 style replacements. The assembled Pathway text passes `check_note_style_text.py` after presentation macros are unwrapped. XeLaTeX compiled 293 pages without errors or overfull boxes; I visually checked the resulting PDF pages corresponding to source pages 12, 33–34, 43, 53, 55, 65–66, and 88 for readable bold/color emphasis.
