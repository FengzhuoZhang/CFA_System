from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import subprocess, sys, re, os
folder=Path(sys.argv[1]); files=sorted(folder.glob('image*'),key=lambda p:int(re.search(r'(\d+)',p.stem).group(1)))
def ocr(p):
    env=os.environ.copy();env['DYLD_LIBRARY_PATH']='/usr/local/Cellar/libtiff/4.4.0_1/lib'
    r=subprocess.run(['/usr/local/bin/tesseract',str(p),'stdout','-l','eng','--psm','6'],capture_output=True,text=True,env=env)
    return p.name, r.stdout.strip().replace('\n',' | ')
with ThreadPoolExecutor(max_workers=8) as pool:
    results=list(pool.map(ocr,files))
for name,txt in results: print(f'{name}\t{txt}')
