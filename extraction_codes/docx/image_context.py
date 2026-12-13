from pathlib import Path
import sys,re
p=Path(sys.argv[1]); chunks=p.read_text().split('\n\n')
for i,c in enumerate(chunks):
    m=re.search(r'\{[^{}]*/image(\d+)\.png\}',c)
    if not m: continue
    def short(s):
        return re.sub(r'\s+',' ',s).replace('\\includegraphics','IMG')[:240]
    print('###',m.group(1), 'para',i)
    for j in (i-2,i-1,i,i+1):
        if 0<=j<len(chunks): print(j,short(chunks[j]))
