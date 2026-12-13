import json, logging, re, shutil, sys, unicodedata
from collections import defaultdict
from pathlib import Path

import pdfplumber
from pypdf import PdfReader

from c4_formula_overrides import OVERRIDES as C4_OVERRIDES

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'extracted_files'
PICS = OUT / 'pictures'
OUT.mkdir(exist_ok=True)
PICS.mkdir(exist_ok=True)
logging.getLogger('pdfminer').setLevel(logging.ERROR)

C4_VISUALS = {
    1:[2], 2:[1], 3:[1,2], 4:[1,2], 5:[1,2], 6:[1], 7:[1],
    8:[3], 9:[2], 10:[1,2], 11:[1], 12:[1], 13:[1], 14:[1],
    15:[3,4], 19:[2], 21:[1], 22:[1], 40:[1], 52:[1]
}
PW_VISUALS = {
    6:[1], 17:[1], 19:[1,2], 20:[2], 36:[1], 40:[1], 54:[1],
    56:[1], 57:[1,2], 58:[1,2], 59:[1], 60:[2], 61:[1,2], 62:[1],
    82:[1,2,3], 83:[1], 84:[1], 85:[1,2], 87:[2], 89:[1],
    90:[1,2,3], 91:[2], 92:[1], 96:[1], 105:[1],
    108:[1], 110:[1], 117:[1], 126:[1], 129:[1],
    135:[1,2], 136:[1], 145:[1], 151:[1]
}

def escape_tex(s):
    s = unicodedata.normalize('NFKC', s.replace('\x00','ft').replace('\ufeff',''))
    s = ''.join(ch for ch in s if ch == '\t' or ch == '\n' or ord(ch) >= 32)
    d = {'\\':r'\textbackslash{}', '{':r'\{', '}':r'\}', '$':r'\$',
         '&':r'\&', '#':r'\#', '%':r'\%', '_':r'\_',
         '^':r'\textasciicircum{}', '~':r'\textasciitilde{}'}
    return ''.join(d.get(ch,ch) for ch in s)

def source_line(line):
    if not line.strip():
        return ''
    raw = line.strip()
    if re.match(r'^第.{1,8}章', unicodedata.normalize('NFKC', raw)):
        return r'\subsection*{' + escape_tex(raw) + '}\n'
    n = len(line)-len(line.lstrip(' '))
    indent = min(n*0.65, 18)
    return (r'\noindent\hspace*{' + f'{indent:.1f}mm' + '}' + escape_tex(raw) + r'\par' + '\n')

def ocr_lines(rec):
    return [x['text'].strip() for x in rec['lines'] if x['text'].strip()]

def embedded_block(name, rec, visual, overrides):
    if visual:
        out = ['\\medskip\\noindent\\textit{Figure from the original page:}\\par\n']
    else:
        out = ['\\medskip\\noindent\\textit{Embedded material from the original page:}\\par\n']
    if name in overrides:
        out.append(overrides[name] + '\n')
    elif not visual:
        for line in ocr_lines(rec):
            out.append(r'{\small\noindent ' + escape_tex(line) + r'\par}' + '\n')
    if visual:
        out.append(r'\begin{center}\includegraphics[width=\linewidth,height=.56\textheight,keepaspectratio]{' + name + r'}\end{center}' + '\n')
    return ''.join(out)

def run(srcname, prefix, images_dir, ocr_file, visuals, overrides):
    src = ROOT / 'original_files' / srcname
    png_records = json.load(open(images_dir / f'{prefix}_inventory.json'))
    by_page = defaultdict(list)
    for rec in png_records: by_page[rec['page']].append(rec)
    ocr = {Path(rec['file']).name:rec for rec in map(json.loads, open(ocr_file))}
    reader = PdfReader(src)
    with pdfplumber.open(src) as doc:
        result = [r'''\documentclass[UTF8,11pt]{ctexart}
\usepackage[margin=23mm]{geometry}
\usepackage{amsmath,amssymb,graphicx}
\graphicspath{{pictures/}{extracted_files/pictures/}}
\setlength{\parindent}{0pt}
\setlength{\parskip}{1pt}
\sloppy
\emergencystretch=2em
\title{''' + escape_tex(src.stem) + r'''}
\author{}
\date{}
\begin{document}
\maketitle
''']
        image_count = 0
        for pi, (page, geo) in enumerate(zip(reader.pages, doc.pages), 1):
            text = page.extract_text(extraction_mode='layout')
            lines = text.splitlines()
            nonempty = [i for i,s in enumerate(lines) if s.strip()]
            if pi > 1: result.append('\\clearpage\n')
            result.append(f'\\section*{{Original page {pi}}}\n')
            inserts = defaultdict(list)
            # Text line positions and page image positions share the PDF coordinate system.
            chars = geo.chars
            top0 = min((c['top'] for c in chars), default=40)
            top1 = max((c['top'] for c in chars), default=geo.height-40)
            i0 = nonempty[0] if nonempty else 0
            i1 = nonempty[-1] if nonempty else max(len(lines)-1,1)
            if i1 == i0: i1 += 1
            scale = (i1-i0) / max(top1-top0,1)
            coords_by_name = defaultdict(list)
            for x in geo.images: coords_by_name[x['name']].append(x['top'])
            for rec in by_page.get(pi,[]):
                name = rec['filename']
                xname = rec['xobj'].rsplit('.',1)[0]
                y = coords_by_name[xname].pop(0) if coords_by_name[xname] else top1
                idx = round(i0 + (y-top0)*scale)
                idx = min(max(idx,0),len(lines))
                is_visual = rec['index'] in visuals.get(pi,[])
                if is_visual:
                    shutil.copy2(images_dir/name, PICS/name)
                    image_count += 1
                inserts[idx].append(embedded_block(name,ocr[name],is_visual,overrides))
            for i,line in enumerate(lines):
                result.extend(inserts[i])
                item = source_line(line)
                if item: result.append(item)
            result.extend(inserts[len(lines)])
        result.append('\\end{document}\n')
    dest = OUT / (src.stem + '.tex')
    dest.write_text(''.join(result), encoding='utf-8')
    print(dest, 'pages',len(reader.pages),'embedded',len(png_records),'visuals',image_count,'bytes',dest.stat().st_size)

pw_overrides = json.load(open(Path(__file__).resolve().parent / 'ocr_data' / 'pw_formula_overrides.json'))
run('Core 4 Derivatives and Risk Management 笔记.pdf','c4',Path('/tmp/c4_images'),Path(__file__).resolve().parent / 'ocr_data' / 'c4_ocr.jsonl',C4_VISUALS,C4_OVERRIDES)
run('Pathway-Portfolio Management 笔记.pdf','pw',Path('/tmp/pw_images'),Path(__file__).resolve().parent / 'ocr_data' / 'pw_ocr.jsonl',PW_VISUALS,pw_overrides)
