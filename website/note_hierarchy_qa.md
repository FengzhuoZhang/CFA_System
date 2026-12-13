# Note hierarchy review

The original five note PDFs use vector circles for most bullets. Their LaTeX
transcriptions retained the text indentation but did not contain `\item`
commands for those native lines. `extraction_codes/pdf/extract_note_bullets.py`
maps the circle positions to native LaTeX lines; `website/note_hierarchy.py`
uses that saved map to rebuild nested HTML lists and first-level topic links.
Literal LaTeX `itemize` and `enumerate` blocks remain intact.

| Note | Matched source bullets | Left-side topics |
| --- | ---: | ---: |
| Core 1 | 727 / 727 | 24 |
| Core 2 | 1,379 / 1,379 | 42 |
| Core 3 | 684 / 684 | 14 |
| Core 4 | 752 / 752 | 15 |
| Pathway | 1,829 / 1,829 | 31 |

All 5,371 source bullets are mapped. One Core 2 page 70 bullet sits beside a
multi-column table fragment (`核心特`). Visual review of the rendered source PDF
confirmed it marks the second table, so it was assigned to that table's header.
This verified assignment is recorded in
`extraction_codes/qa/note_bullets_report.json`.

`python3 website/build_notes.py` rebuilt all 442 source pages and 96 retained
pictures. For each page it checks that reconstructing the lists leaves the
visible text unchanged and produces balanced `<ul>` and `<li>` tags. It also
builds one continuous `full_html` fragment per note, carrying the open list
stack across source page boundaries. This continuous fragment checks the same
visible text and list balance and retains all 442 source-page anchors. An
additional comparison of the generated JSON with Pandoc's original HTML
confirmed all 442 pages keep the same visible text, and every left-side topic
anchor is present in the matching page. Representative first-page topics are
`资本市场预期概述`, `Equity Investment universe`, `相关基础概念`,
`Position Equivalencies/Synthetic Position等价头寸/合成头寸`, and
`Choose a Passive Benchmark Benchmark Selection 选择被动投资的衡量基准`.

Browser review confirmed in-page jumps in both directions, repeat clicks on
the selected topic, active-topic updates while scrolling, and the mobile
Contents control. The Tests view still opens after leaving a long note.
