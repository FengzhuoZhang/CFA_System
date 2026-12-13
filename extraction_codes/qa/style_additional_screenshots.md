# Additional note screenshot emphasis review

The original note PDFs draw most emphasis as colored text, filled rectangles,
underlines, or outlines. Their text-bearing embedded screenshots were
transcribed as editable LaTeX in the earlier extraction. This pass compared
the source images with those transcriptions and added visual emphasis without
turning text-only images back into pictures.

| Source screenshots | LaTeX style restored |
| --- | --- |
| Pathway p1, p15, p27, p29–30 | Factor-table red terms and bold labels; red handwritten P/E results; Pearson/Spearman table outlines; style-score phrases; factor-model formula and benefit/drawback table cues. |
| Pathway p31, p38–39 | Red, blue, and green equation explanations; highlighted portfolio-variance cells; red benchmark and return values; bold factor-model headings. |
| Pathway p137, p156 | Yellow yield cells and red/blue values; highlighted benchmark-manager phrases. |
| Core 3 source images 13, 22, 33–34, 43–45 | Bond attribution labels, weights, durations, and returns; red summary criteria; bold drawdown events; colored fee labels; green opening-asset rows and orange cash-flow cells. |
| Core 4 p31 image 2 | The original equity-swap circle and cash-flow arrows are retained as `pictures/c4_p031_i2.png` beside their editable text transcription. |

The source often uses a red outline or underline around black text. In
editable table cells, the LaTeX uses red text or short color boxes to carry
that emphasis; the table content remains selectable. The source image pixels
are kept only where the content is a genuine diagram. The separate Core 1/2,
Core 3/4, and Pathway style reports record the broader native-text mapping and
their remaining OCR ambiguities.

## Checks

- `qa/check_note_style_text.py` passes all five notes after stripping style
  commands. It permits only explicitly listed screenshot corrections against
  the pre-style Git revision: one Core 1 source heading, three Core 2 table
  cells, five Core 2 screenshot badges, two Core 3 table cells, one Core 3
  manager sentence, six Core 3 **Example** labels, and one Pathway **Example**
  label.
- `qa/audit_outputs.py` finds 11 source documents, 11 LaTeX files, and 96
  picture references pointing to 96 existing images.
- The three native-text audits pass after ignoring presentation macros:
  Core 1/2 have zero line discrepancies, Core 3/4 match their source text
  lines, and Pathway has zero discrepant pages across 4,356 native lines and
  200 mapped image blocks.
- XeLaTeX produced the styled note PDFs: Core 1 (69 pages), Core 2 (170),
  Core 3 (81), Core 4 (114), and Pathway (292).
- The website notes builder produced 442 source-page entries with 96 pictures.
  Red text, yellow fills, bold spans, table-cell fills, and Pathway underlines
  appear in its HTML; no raw xcolor mix names remain. The builder also keeps
  the text and formulas inside framed color boxes and renders bold math as
  MathML.
- Rendered spot checks included Core 1 PDF page 1, Core 2 pages 23–24, Core 3
  pages 11–12, Core 4 pages 36 and 59, and Pathway pages 68 and 269. Their
  colored text and table highlights are visible without clipping; Core 4 PDF
  page 59 also shows the original equity-swap cash-flow diagram beside its
  editable transcription.
- An isolated `rebuild.py --pdf` regenerated all five styled LaTeX notes and
  the equity-swap diagram. All six outputs matched the current files byte for
  byte.
