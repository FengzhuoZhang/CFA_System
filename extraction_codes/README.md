# CFA extraction code

These are the scripts and OCR records used to create LaTeX files in
`../extracted_files` from `../original_files`. The Python scripts target the
renamed `extracted_files` directory. Manual equation and table transcriptions
are embedded in the conversion scripts and override files.

## Rebuild

From the project root:

```sh
python extraction_codes/rebuild.py --dry-run
python extraction_codes/rebuild.py
```

Use `--pdf` or `--docx` to rebuild just one source type. **A rebuild overwrites
the matching `.tex` files.** The saved proofreading postprocessors run after
the base extraction. Keep a copy before rebuilding if you have made any
further manual changes.

The rebuild script extracts PDF images into `/private/tmp/cfa_core{1,2,3}_imgs`
and `/tmp/{c4,pw}_images`, and Pandoc media into `/tmp/cfa_docx_conversion`.
These are temporary intermediates. The saved OCR records in `pdf/ocr_data`
allow the PDF conversion to be rerun without repeating OCR. Source PDF and DOCX
files must retain their current names in `original_files`.

## Source to code map

| Source files | Extraction code |
| --- | --- |
| Core 1–3 `笔记.pdf` | `pdf/cfa_convert_pdfs.py`; image text from `pdf/ocr_data/cfa_core*_ocr*.json` |
| Core 2 `笔记.pdf` matrix correction | `pdf/replace_core2_matrices.py` |
| Core 4 and Pathway `笔记.pdf` | `pdf/pdf_images_contact.py`, `pdf/generate_pdf_notes_tex.py`, `pdf/c4_formula_overrides.py`, `pdf/ocr_data/pw_formula_overrides.json` |
| Core 1–3 `题库.docx` | Pandoc, then `docx/transform_docx_core1.py`, `transform_docx_core2.py`, or `transform_docx_core3.py` |
| Core 4 `题目.docx` | Pandoc, then `docx/transform_core4.py` |
| Core 5 `题库.docx` | Pandoc, then `docx/transform_core5.py` |
| Pathway `题库.docx` | Pandoc, then `docx/transform_pathway.py` |
| `2022_2025_mock_exam` PDF sessions and answer keys | `pdf/extract_2022_2025_mock_exams.py` |
| `2026_mock_exam` scanned mock questions, answers, and PP files | `pdf/ocr_2026_exam.py`, `pdf/ocr_2026_vision.swift`, then `pdf/build_2026_exam_tex.py` |
| `PZ_exam` scanned PDF question banks with answers | `pdf/extract_pz_exams.py`, `pdf/pz_vision_jsonl.swift` |

The three exam extractors save one paired LaTeX file for each question paper or
self-contained exam PDF. Output `.tex` and `.pdf` stems match the corresponding
original question PDF stems, including the Chinese 2026 filenames. The
extractors join OCR-wrapped prose into complete sentences while retaining
separate options, questions, answers, formulas, and table rows. Their
structured per-question records are in
`qa/2022_2025_mock_items.json`, `qa/2026_mock_items.json`, and
`qa/pz_exam_items.json`; `website/build_exam_questions.py` uses them to build
the three exam pages and their shared wrong-question set. The accompanying
`qa/*report.json` files record pairing and OCR checks. The `rebuild.py` command
above applies to the original note and Word sources; run the matching exam
extractor when its source PDFs change.
Run `python3 extraction_codes/qa/check_exam_line_reflow.py` after an exam
rebuild to flag any likely prose continuations still split across lines.

The scanned-exam table audits are `qa/pz_verified_tables.json` and
`qa/2026_mock_table_audit.json`, with the latter's cell-by-cell corrections in
`qa/2026_table_review_root.json` and `qa/2026_table_review_agent2.json`.
`qa/render_2026_table_crops.py` renders temporary source regions for review,
and `qa/2026_table_review_root.py` reproduces its PP1/PP6 review record.
`qa/2026_ocr_proofread_report.json` records the follow-up correction of
recurring OCR errors and explicit option labels in the 2026 exams.
The follow-up PZ visual reviews are saved in `qa/pz_remaining_*.json`.
Each file records its reviewed source pages, exact table rows or bounded
replacement regions, and any false table detections. `pdf/extract_pz_exams.py`
loads these records when rebuilding the paired LaTeX and website question data.
`qa/pz_table_proofread_coverage.json` checks dense-table page coverage and
confirms that verified table cells reach the structured website question data.

`docx/postprocess_docx.py` is imported by the Core 4, Core 5, and Pathway
transforms and applies their page and table formatting before they write the
LaTeX output. The other `docx` files are the
contact-sheet, image-context, and OCR helpers used during transcription.
`docx/postprocess_core4_proofread.py` corrects the three Core 4 currency
hedging answer tables using unique question markers; the rebuild runs it after
the Core 4 transform.
The three `docx/proofread_pathway_*tables.py` scripts correct seven Pathway
question tables, their seven answer tables, and two numeric tables. They are
run once, in order, after the Pathway transform.
`pdf/make_pw_overrides.py` records the manually transcribed Pathway formulas;
`pdf/add_pw_table_overrides.py` adds two table transcriptions. Their combined
result is saved in `pdf/ocr_data/pw_formula_overrides.json`.

The PDF proofreading scripts are in `pdf/proofreading`. After Core 1–3
extraction, the rebuild runs `proofread_core123_tables.py`,
`line_proof_core12.py`, and `proofread_core3_lines.py`. After the Core 4 and
Pathway base extraction, it runs `fix_core4.py`, `fix_core4_fx.py`,
`proofread_core4_lines.py`, `fix_pathway.py`, `fix_pathway_more.py`,
`fix_pathway_other_tables.py`, `fix_pathway_lineproof.py`,
`proofread_pathway_114_170.py`, `fix_pathway_early_verbatim.py`, and
`fix_pathway_layout.py`, in that order. These corrections preserve the line-by-line review of native PDF text
and the visual review of embedded screenshots. The Core 4 page 19 payoff
diagram is reinserted by `fix_core4.py` after the bull-spread table.

The final PDF pass restores source emphasis with `style_core12.py`,
`style_core34.py`, `style_core3_screenshot_tables.py`,
`style_core3_bond_table.py`, `style_core3_late_screenshots.py`,
`style_core34_screenshot_gaps.py`,
`style_pathway.py`,
`style_pathway_screenshots.py`, `style_pathway_screenshots_more.py`,
`style_pathway_screenshots_late.py`, `style_pathway_screenshots_finishing.py`,
`style_pathway_early_screenshots.py`, and
`style_pathway_equation_screenshots.py`, followed by
`style_pathway_layout.py`, `style_pathway_screenshots_tail.py`,
`style_pathway_remaining_early.py`, and `style_pathway_late_gaps.py`.
`restore_core4_equity_swap_diagram.py` also retains the source page 31
cash-flow arrows alongside their text transcription.
These postprocessors map PDF text color, yellow fill, and bold glyphs to
`\textcolor`, `\colorbox`, and `\textbf` in the LaTeX. The source emphasis is
drawn into the PDF pages rather than stored as PDF Highlight annotations.
Text transcribed from screenshots is kept as editable text and is styled where
the source image shows corresponding emphasis. `rebuild.py --pdf` runs these
passes after the earlier proofreading corrections.

## Dependencies

- Python 3 with `pypdf`, `pdfplumber`, and `Pillow` (see `requirements.txt`).
- Pandoc for DOCX to LaTeX conversion.
- Poppler (`pdfimages`, `pdftotext`) for PDF image and text extraction. The
  scripts look for Poppler on `PATH` or at the runtime location used for the
  original extraction on this computer.
- Tesseract for optional re-OCR of Core 1–3 images.
- XeLaTeX with `ctex` for compiling the generated LaTeX.

The Core 4 and Pathway OCR records were produced with macOS Vision. They are
included in `pdf/ocr_data`; `pdf/vision_jsonl.swift` can recreate that record
format if needed. The OCR data, transcribed formulas, and diagram selections
were reviewed during the original conversion. `rebuild.py` uses those saved
decisions rather than classifying images again.

## Proofreading records

The line-by-line Word question-bank review is recorded in
`qa/docx_question_banks.md`. Run `python3 extraction_codes/qa/compare_docx_text.py`
from the workspace root to regenerate the six word-level comparison reports
under `qa/diffs/`. The reports list every difference span with its source and
LaTeX line numbers; they aid review of formula notation, table cell order, and
text transcribed from embedded screenshots.

The PDF page-by-page and image-by-image review records are
`qa/core1_core2_pdf.md`, `qa/core3_core4_pdf.md`, and `qa/pathway_pdf.md`.
They identify source ambiguities and the precise pages checked. The native
text audit scripts are `qa/check_core12_native.py`,
`pdf/proofreading/verify_core34_native.py`, and
`pdf/proofreading/audit_pathway.py`.
`qa/pathway_retained_graphics.md` explains each retained Pathway figure, and
`qa/pathway_early_structured.md` records the second pass over its early
tables. Run `python3 extraction_codes/qa/audit_outputs.py` to verify that every
source has a LaTeX file and every picture is referenced.

`qa/check_note_style_text.py` compares the five styled notes with the saved
pre-styling Git revision, stripping presentation commands first. It checks
that restoring emphasis did not change the proofread text. The native-text
audits also strip these commands before comparing PDF text to LaTeX.
The visual style reviews are in `qa/style_core12.md`,
`qa/style_core3_screenshot_tables.md`, `qa/style_core34.md`,
`qa/style_pathway.md`, `qa/style_pathway_remaining_early.md`,
`qa/style_pathway_late_gaps.md`, and `qa/style_additional_screenshots.md`.
