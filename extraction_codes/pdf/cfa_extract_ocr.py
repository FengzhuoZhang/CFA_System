import concurrent.futures
import json
import os
from pathlib import Path
import subprocess

BASE = Path('/private/tmp')
DATA = Path(__file__).resolve().parent / 'ocr_data'
DATA.mkdir(exist_ok=True)
TESS = '/usr/local/Cellar/tesseract/5.2.0/bin/tesseract'
ENV = dict(os.environ, DYLD_LIBRARY_PATH='/usr/local/Cellar/libtiff/4.4.0_1/lib')

def ocr(path):
    p = subprocess.run([TESS, str(path), 'stdout', '-l', 'eng', '--psm', '11'], env=ENV, capture_output=True, text=True)
    return path.name, p.stdout.strip(), p.stderr.strip() if p.returncode else ''

for core in (1,2,3):
    files = sorted((BASE / f'cfa_core{core}_imgs').glob('*.png'))
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
        vals = list(ex.map(ocr, files))
    data = {name: {'text': result, 'error': err} for name,result,err in vals}
    (DATA / f'cfa_core{core}_ocr11.json').write_text(json.dumps(data,ensure_ascii=False,indent=2))
    print(core, len(files), 'errors',sum(bool(x[2]) for x in vals),'empty',sum(not bool(x[1]) for x in vals))
