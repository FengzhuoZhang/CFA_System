"""Compare each Pathway PDF page with its LaTeX text and mapped screenshot blocks.

Usage (with the extraction runtime Python):
    python audit_pathway.py

The JSON report goes to /tmp/pathway_audit.json by default. This audit checks native
PDF lines exactly and maps each embedded screenshot to its LaTeX block. The OCR
comparison is a triage aid; visual review is still needed where OCR disagrees.
"""
import argparse
import difflib
import json
import logging
import re
import sys
import unicodedata
from collections import defaultdict
from pathlib import Path

import pdfplumber
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'extraction_codes' / 'qa'))
from check_note_style_text import strip_style
PDF = ROOT / 'original_files/Pathway-Portfolio Management 笔记.pdf'
TEX = ROOT / 'extracted_files/Pathway-Portfolio Management 笔记.tex'
INVENTORY = ROOT / 'extraction_codes/pdf/ocr_data/pw_inventory.json'
FIRST_OCR = ROOT / 'extraction_codes/pdf/ocr_data/pw_ocr.jsonl'
SECOND_OCR = ROOT / 'extraction_codes/pdf/ocr_data/pw_vision_check.jsonl'
MARKER = re.compile(r'\\medskip\\noindent\\textit\{(Embedded material|Figure) from the original page:\}\\par')
NATIVE_LINE = re.compile(r'\\noindent\\hspace\*\{[^}]+\}([^\n]+)\\par$')
logging.getLogger('pdfminer').setLevel(logging.ERROR)


def escape_tex(s):
    s = unicodedata.normalize('NFKC', s.replace('\x00', 'ft').replace('\ufeff', ''))
    s = ''.join(c for c in s if c in '\t\n' or ord(c) >= 32)
    d = {'\\': r'\textbackslash{}', '{': r'\{', '}': r'\}', '$': r'\$',
         '&': r'\&', '#': r'\#', '%': r'\%', '_': r'\_',
         '^': r'\textasciicircum{}', '~': r'\textasciitilde{}'}
    return ''.join(d.get(c, c) for c in s)


def tex_native_lines(segment):
    result = []
    for line in segment.splitlines():
        m = NATIVE_LINE.fullmatch(line)
        if m:
            result.append(m.group(1))
        elif line.startswith(r'\subsection*{') and line.endswith('}'):
            result.append(line[len(r'\subsection*{'):-1])
    return result


def ocr_records(path):
    return {Path(row['file']).name: row
            for row in map(json.loads, path.open(encoding='utf-8'))}


def normalized(s):
    return re.sub(r'[^A-Za-z0-9一-龥]+', '', s).lower()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--second-ocr', type=Path, default=SECOND_OCR)
    ap.add_argument('--out', type=Path, default=Path('/tmp/pathway_audit.json'))
    args = ap.parse_args()
    inventory = json.loads(INVENTORY.read_text())
    by_page = defaultdict(list)
    for item in inventory:
        by_page[item['page']].append(item)
    first = ocr_records(FIRST_OCR)
    second = ocr_records(args.second_ocr) if args.second_ocr else {}
    source = PdfReader(PDF)
    parts = re.split(r'\\section\*\{Original page (\d+)\}\n', strip_style(TEX.read_text()))
    tex_pages = {int(parts[i]): parts[i + 1] for i in range(1, len(parts) - 1, 2)}
    report = []
    with pdfplumber.open(PDF) as geometry:
        for number, (pdf_page, geo_page) in enumerate(zip(source.pages, geometry.pages), 1):
            expected = [escape_tex(line.strip()) for line in
                        pdf_page.extract_text(extraction_mode='layout').splitlines()
                        if line.strip()]
            actual = tex_native_lines(tex_pages[number])
            native_diff = list(difflib.unified_diff(expected, actual, n=0))
            positions = defaultdict(list)
            for image in geo_page.images:
                positions[image['name']].append(image['top'])
            mapped = []
            for image in by_page[number]:
                name = image['xobj'].rsplit('.', 1)[0]
                mapped.append((positions[name].pop(0), image))
            mapped.sort(key=lambda pair: pair[0])
            segment = tex_pages[number]
            markers = list(MARKER.finditer(segment))
            merged_images = []
            # The formula and four tables on page 33 are transcribed together in
            # one corrected block; the malformed duplicate OCR block was removed.
            if number == 33 and len(mapped) == len(markers) + 1:
                merged_images = [item['filename'] for _, item in mapped
                                 if item['filename'] == 'pw_p033_i2.png']
                mapped = [(y, item) for y, item in mapped
                          if item['filename'] not in merged_images]
            if len(mapped) != len(markers):
                raise RuntimeError(f'Page {number}: {len(mapped)} images, {len(markers)} blocks')
            blocks = []
            for (_, image), marker in zip(mapped, markers):
                end_match = re.search(
                    r'(?:\\medskip\\noindent\\textit\{|\\noindent\\hspace\*\{|\\subsection\*\{|\\clearpage|\\end\{document\})',
                    segment[marker.end():])
                end = marker.end() + end_match.start() if end_match else len(segment)
                block = segment[marker.end():end].strip()
                kind = 'figure' if marker.group(1) == 'Figure' else (
                    'raw' if block.startswith(r'{\small\noindent ') else 'structured')
                filename = image['filename']
                first_lines = [line['text'] for line in first[filename]['lines']]
                second_lines = [line['text'] for line in second.get(filename, {}).get('lines', [])]
                score = (difflib.SequenceMatcher(None,
                         normalized(' '.join(first_lines)),
                         normalized(' '.join(second_lines))).ratio()
                         if second else None)
                blocks.append(dict(file=filename, kind=kind, text=block,
                                   first_lines=first_lines, second_lines=second_lines,
                                   ocr_similarity=score))
            report.append(dict(page=number, source_lines=len(expected),
                               tex_lines=len(actual), native_diff=native_diff,
                               images=blocks, merged_images=merged_images))
    args.out.write_text(json.dumps(report, ensure_ascii=False, indent=2))
    print(f'{len(report)} pages; '
          f'{sum(p["source_lines"] for p in report)} native source lines; '
          f'{sum(bool(p["native_diff"]) for p in report)} pages with native-line differences; '
          f'{sum(len(p["images"]) + len(p["merged_images"]) for p in report)} images')


if __name__ == '__main__':
    main()
