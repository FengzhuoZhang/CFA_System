"""Check every native PDF text line against the corresponding LaTeX page.

Run from any directory.  This deliberately checks the PDF's embedded text
layer; scanned image blocks require separate visual proofreading.
"""

from pathlib import Path
import difflib
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
POPPLER = Path('/Users/fengzz/.cache/codex-runtimes/codex-primary-runtime/dependencies/native/poppler/poppler/bin')
sys.path.insert(0, str(ROOT / 'extraction_codes' / 'pdf'))
sys.path.insert(0, str(ROOT / 'extraction_codes' / 'qa'))
from cfa_convert_pdfs import text_lines  # noqa: E402
from check_note_style_text import strip_style

STEMS = ('Core 1 Asset Allocation 笔记', 'Core 2 Portfolio Construction 笔记')


def tex_pages(tex: str) -> dict[int, str]:
    matches = list(re.finditer(r'\\subsection\*\{Source page (\d+)\}', tex))
    return {
        int(m.group(1)): tex[m.end():matches[i + 1].start() if i + 1 < len(matches) else len(tex)]
        for i, m in enumerate(matches)
    }


def main() -> int:
    errors = 0
    for stem in STEMS:
        pdf = ROOT / 'original_files' / (stem + '.pdf')
        tex = (ROOT / 'extracted_files' / (stem + '.tex')).read_text(encoding='utf-8')
        result = subprocess.run([str(POPPLER / 'pdftotext'), '-layout', str(pdf), '-'], capture_output=True, check=True)
        source_pages = result.stdout.decode('utf-8', 'replace').split('\f')[:-1]
        output_pages = tex_pages(tex)
        print(f'{stem}: {len(source_pages)} PDF pages; {len(output_pages)} LaTeX pages')
        if set(output_pages) != set(range(1, len(source_pages) + 1)):
            print('  Page marker mismatch')
            errors += 1
        for p, source in enumerate(source_pages, 1):
            expected = text_lines(source, indent=True)
            chunk = output_pages.get(p, '')
            m = re.search(r'\\begingroup\\small\n(.*?)\\endgroup', chunk, re.S)
            if not m:
                print(f'  Page {p}: missing native text group')
                errors += 1
                continue
            actual = strip_style(m.group(1)).splitlines()
            if actual != expected:
                print(f'  Page {p}: native text mismatch')
                print('\n'.join(difflib.unified_diff(expected, actual, fromfile='PDF text', tofile='LaTeX', lineterm=''))[:2500])
                errors += 1
            else:
                print(f'  Page {p}: {len(expected)} native text lines match')
    print(f'Native text discrepancies: {errors}')
    return int(errors != 0)


if __name__ == '__main__':
    raise SystemExit(main())
