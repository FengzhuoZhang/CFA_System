"""Regenerate the initial LaTeX extraction from original_files.

The OCR records and manual image transcriptions used for the original pass are
saved in pdf/ocr_data. This script overwrites the corresponding .tex files in
extracted_files and then runs the saved proofreading postprocessors. Any newer
manual edits made outside these scripts should be reapplied separately.
"""

from __future__ import annotations

import argparse
import importlib.util
from pathlib import Path
import shutil
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
ORIGINAL = ROOT / 'original_files'
PDF = HERE / 'pdf'
DOCX = HERE / 'docx'
PDF_PROOF = PDF / 'proofreading'
POPPLER_FALLBACK = Path(
    '/Users/fengzz/.cache/codex-runtimes/codex-primary-runtime/'
    'dependencies/native/poppler/poppler/bin'
)


def executable(name: str) -> str:
    found = shutil.which(name)
    if found:
        return found
    fallback = POPPLER_FALLBACK / name
    if fallback.exists():
        return str(fallback)
    raise FileNotFoundError(f'{name} is required')


def pdf_python() -> str:
    if all(importlib.util.find_spec(module) for module in ('pypdf', 'pdfplumber', 'PIL')):
        return sys.executable
    runtime = Path(
        '/Users/fengzz/.cache/codex-runtimes/codex-primary-runtime/'
        'dependencies/python/bin/python'
    )
    if runtime.exists():
        return str(runtime)
    raise ImportError('Install the packages in extraction_codes/requirements.txt')


def run(args: list[str], dry_run: bool) -> None:
    print(' '.join(str(arg) for arg in args))
    if not dry_run:
        subprocess.run(args, check=True, cwd=ROOT)


def rebuild_pdf(dry_run: bool) -> None:
    pdfimages = executable('pdfimages')
    python = pdf_python()
    for core, stem in (
        (1, 'Core 1 Asset Allocation 笔记'),
        (2, 'Core 2 Portfolio Construction 笔记'),
        (3, 'Core 3 Performance Measurement 笔记'),
    ):
        image_dir = Path(f'/private/tmp/cfa_core{core}_imgs')
        if not dry_run:
            image_dir.mkdir(parents=True, exist_ok=True)
            for old in image_dir.glob('img-*.png'):
                old.unlink()
        run([pdfimages, '-png', str(ORIGINAL / f'{stem}.pdf'), str(image_dir / 'img')], dry_run)

    run([python, str(PDF / 'cfa_convert_pdfs.py')], dry_run)
    run([python, str(PDF / 'replace_core2_matrices.py')], dry_run)
    run([python, str(PDF_PROOF / 'proofread_core123_tables.py'), 'core1', 'core2', 'core3'], dry_run)
    run([python, str(PDF_PROOF / 'line_proof_core12.py')], dry_run)
    run([python, str(PDF_PROOF / 'proofread_core3_lines.py')], dry_run)

    for stem, prefix, image_dir in (
        ('Core 4 Derivatives and Risk Management 笔记', 'c4', Path('/tmp/c4_images')),
        ('Pathway-Portfolio Management 笔记', 'pw', Path('/tmp/pw_images')),
    ):
        run([
            python,
            str(PDF / 'pdf_images_contact.py'),
            str(ORIGINAL / f'{stem}.pdf'),
            prefix,
            str(image_dir),
        ], dry_run)
    run([python, str(PDF / 'generate_pdf_notes_tex.py')], dry_run)
    for script in (
        'fix_core4.py',
        'fix_core4_fx.py',
        'proofread_core4_lines.py',
        'fix_pathway.py',
        'fix_pathway_more.py',
        'fix_pathway_other_tables.py',
        'fix_pathway_lineproof.py',
        'proofread_pathway_114_170.py',
        'fix_pathway_early_verbatim.py',
        'fix_pathway_layout.py',
    ):
        run([python, str(PDF_PROOF / script)], dry_run)
    for script in (
        'style_core12.py',
        'style_core34.py',
        'restore_core4_equity_swap_diagram.py',
        'style_core3_screenshot_tables.py',
        'style_core3_bond_table.py',
        'style_core3_late_screenshots.py',
        'style_core34_screenshot_gaps.py',
        'style_pathway.py',
        'style_pathway_screenshots.py',
        'style_pathway_screenshots_more.py',
        'style_pathway_screenshots_late.py',
        'style_pathway_screenshots_finishing.py',
        'style_pathway_early_screenshots.py',
        'style_pathway_equation_screenshots.py',
        'style_pathway_layout.py',
        'style_pathway_screenshots_tail.py',
        'style_pathway_remaining_early.py',
        'style_pathway_late_gaps.py',
    ):
        run([python, str(PDF_PROOF / script)], dry_run)


def rebuild_docx(dry_run: bool) -> None:
    pandoc = executable('pandoc')
    sources = (
        ('Core 1 Asset Allocation 题库', 'core1qa', 'transform_docx_core1.py'),
        ('Core 2 Portfolio Construction 题库', 'docx_core2', 'transform_docx_core2.py'),
        ('Core 3 Performance Measurement 题库', 'docx_core3', 'transform_docx_core3.py'),
        ('Core 4 Derivatives and Risk Management 题目', 'core4', 'transform_core4.py'),
        ('Core5：Ethical and ProfessionalStandards题库', 'core5', 'transform_core5.py'),
        ('Pathway-Portfolio Management 题库', 'pathway', 'transform_pathway.py'),
    )
    for stem, folder, transform in sources:
        work = Path('/tmp/cfa_docx_conversion') / folder
        if not dry_run:
            work.mkdir(parents=True, exist_ok=True)
        run([
            pandoc,
            str(ORIGINAL / f'{stem}.docx'),
            '-f', 'docx', '-t', 'latex', '--standalone', '--wrap=none',
            f'--extract-media={work}', '-o', str(work / 'out.tex'),
        ], dry_run)
        run([sys.executable, str(DOCX / transform)], dry_run)
        if stem == 'Core 4 Derivatives and Risk Management 题目':
            run([sys.executable, str(DOCX / 'postprocess_core4_proofread.py')], dry_run)
        if stem == 'Pathway-Portfolio Management 题库':
            run([sys.executable, str(DOCX / 'proofread_pathway_docx_tables.py')], dry_run)
            run([sys.executable, str(DOCX / 'proofread_pathway_question_tables.py')], dry_run)
            run([sys.executable, str(DOCX / 'proofread_pathway_numeric_tables.py')], dry_run)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pdf', action='store_true', help='Rebuild the five PDF notes')
    parser.add_argument('--docx', action='store_true', help='Rebuild the six DOCX question banks')
    parser.add_argument('--dry-run', action='store_true', help='Print the commands without changing files')
    args = parser.parse_args()
    if not args.dry_run:
        (ROOT / 'extracted_files').mkdir(exist_ok=True)
    pdf = args.pdf or not args.docx
    docx = args.docx or not args.pdf
    if pdf:
        rebuild_pdf(args.dry_run)
    if docx:
        rebuild_docx(args.dry_run)


if __name__ == '__main__':
    main()
