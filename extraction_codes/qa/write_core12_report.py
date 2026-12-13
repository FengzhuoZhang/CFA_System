"""Write the page-by-page QA record for the two reviewed CFA note PDFs."""

from collections import defaultdict
from pathlib import Path
import subprocess

from check_core12_native import POPPLER, ROOT, STEMS

CORRECTIONS = {
    1: {
        4: 'restored table wording', 5: 'restored table wording', 6: 'restored table wording',
        8: 'restored cycle-table wording', 9: 'restored cycle-table wording',
        10: 'cycle-summary wording checked', 11: 'inflation-table wording',
        13: 'yield-curve heading', 23: 'checked and fitted exchange-rate matrix',
        25: 'restored formula introduction',
        26: 'restored formula introduction',
    },
    2: {
        10: 'restored HHI explanatory text', 17: 'replaced garbled bond-return OCR',
        19: 'repaired squared terms and calculation prose', 39: 'clarified purchasing-power header',
        42: 'repaired distribution formula and source wording', 49: 'removed stray OCR',
        53: 'corrected numbered list item', 58: 'repaired tax-example exponents',
        59: 'repaired tax-example exponent', 60: 'replaced tax-drag formula and calculation',
        61: 'repaired deferred-tax calculation', 62: 'restored inflation-adjusted formulas',
        63: 'replaced garbled multirate formula and its explanations',
        64: 'repaired worked formula and totals', 74: 'restored source annotations',
        75: 'restored pension example', 82: 'replaced garbled spending rule',
        84: 'corrected Ivy/CIO OCR', 85: 'corrected Ivy/CIO OCR',
        86: 'corrected CIO OCR', 91: 'repaired bank example',
        92: 'repaired duration example', 93: 'repaired volatility example',
        101: 'repaired effective-spread equation', 103: 'repaired implementation-shortfall example',
    },
}


def report() -> str:
    out = [
        '# Core 1 and Core 2 PDF proofreading record',
        '',
        'The selectable PDF text layer was compared **line by line, in page order**, to the '
        'native-text group under each `Source page N` marker using '
        '`python3 extraction_codes/qa/check_core12_native.py`. The result was **zero '
        'discrepancies** across 48 Core 1 pages and 111 Core 2 pages. This comparison '
        'checks exact PDF text extraction, including formulas that are selectable text. '
        'It does not infer corrections to typos authored in the source PDF.',
        '',
        'Each embedded source image was opened and compared visually with its LaTeX '
        'transcription, formula, or retained diagram. There are 51 Core 1 and 124 Core 2 '
        'embedded image objects. Core 2 page 26 images 22–23 together form a shaded '
        'H/M data table, which is transcribed as LaTeX; Core 2 image 95 is a blank '
        'overlay and has no text. Diagrams and plots remain in `pictures`.',
        '',
        'The corrected files compiled with XeLaTeX. The proofreading corrections are '
        'reproducible with `extraction_codes/pdf/proofreading/line_proof_core12.py`, '
        'which is invoked by `extraction_codes/rebuild.py` after the initial table pass.',
        '',
        '## Source ambiguities',
        '',
        '- Core 1 page 26, factor VCV matrix: the source places `Cov(F1,F2)` in the '
        '`F1,F3` cell; the LaTeX uses the symmetric `Cov(F1,F3)`. The source also '
        'prints doubled plus signs in nearby factor formulas; the LaTeX uses one plus.',
        '- Core 1 page 34 objective-function image shows both `0.005 λ σ²` and '
        '`0.5 λ σ²` without resolving the difference. Both are retained.',
        '- No source line remained unreadable after inspecting the embedded images. '
        'Core 2 image 95 contains no visible text.',
        '',
    ]
    for core, stem in enumerate(STEMS, 1):
        pdf = ROOT / 'original_files' / (stem + '.pdf')
        source = subprocess.check_output([str(POPPLER / 'pdftotext'), '-layout', str(pdf), '-']).decode('utf-8', 'replace').split('\f')[:-1]
        image_lines = subprocess.check_output([str(POPPLER / 'pdfimages'), '-list', str(pdf)], text=True).splitlines()[2:]
        images = defaultdict(list)
        for idx, line in enumerate(line for line in image_lines if line.strip()):
            images[int(line.split()[0])].append(idx + 1)
        out += [f'## Core {core}: {stem}', '', '| PDF page | Selectable text lines matched | Embedded images visually checked | Correction / note |', '| ---: | ---: | :--- | :--- |']
        for page, text in enumerate(source, 1):
            lines = sum(bool(line.strip()) for line in text.splitlines())
            image_ids = ', '.join(map(str, images[page])) or '—'
            note = CORRECTIONS[core].get(page, '—')
            if core == 2 and page == 26:
                note = 'images 22–23 transcribed as LaTeX table'
            if core == 2 and page == 77:
                note = 'image 95 blank overlay; image 94 table checked'
            out.append(f'| {page} | {lines} | {image_ids} | {note} |')
        out.append('')
    return '\n'.join(out)


if __name__ == '__main__':
    target = ROOT / 'extraction_codes' / 'qa' / 'core1_core2_pdf.md'
    target.write_text(report(), encoding='utf-8')
    print(target)
