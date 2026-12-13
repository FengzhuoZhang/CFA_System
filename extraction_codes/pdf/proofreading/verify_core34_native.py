"""Verify every native PDF text line against Core 3/4 LaTeX page blocks.

Requires pypdf and the bundled Poppler tools. This checks extractable text;
embedded screenshots require the visual QA record in extraction_codes/qa.
"""

from pathlib import Path
from difflib import SequenceMatcher
import importlib.util
import re
import sys
import unicodedata
from pypdf import PdfReader

ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT/'extraction_codes/qa'))
from check_note_style_text import strip_style
src3=ROOT/'original_files/Core 3 Performance Measurement 笔记.pdf'
src4=ROOT/'original_files/Core 4 Derivatives and Risk Management 笔记.pdf'
tex3=ROOT/'extracted_files/Core 3 Performance Measurement 笔记.tex'
tex4=ROOT/'extracted_files/Core 4 Derivatives and Risk Management 笔记.tex'
spec=importlib.util.spec_from_file_location('conv',ROOT/'extraction_codes/pdf/cfa_convert_pdfs.py')
conv=importlib.util.module_from_spec(spec);spec.loader.exec_module(conv)

def core3():
  src=conv.get_pages(src3)
  s=strip_style(tex3.read_text())
  chunks=re.split(r'\\subsection\*\{Source page (\d+)\}',s)
  assert len(chunks)==101
  for n in range(1,51):
    block=chunks[2*n]
    m=re.search(r'\\begingroup\\small\n(.*?)\n\\endgroup',block,re.S)
    assert m,n
    have=[line for line in m.group(1).splitlines()
          if line.startswith(r'\noindent') and line != r'\noindentExample\par']
    want=[line for line in conv.text_lines(src[n-1],indent=True) if line.startswith(r'\noindent')]
    diffs=[(tag,i1,i2,j1,j2) for tag,i1,i2,j1,j2 in SequenceMatcher(None,want,have).get_opcodes() if tag!='equal']
    print('C3',n,len(want),len(have),len(diffs))
    for tag,i1,i2,j1,j2 in diffs:
      print(' ',tag,'SOURCE',repr(want[i1:i2]),'TEX',repr(have[j1:j2]))
    assert not diffs, ('C3', n)

def esc(s):
    s=unicodedata.normalize('NFKC',s.replace('\x00','ft').replace('\ufeff',''))
    s=''.join(ch for ch in s if ch=='\t' or ch=='\n' or ord(ch)>=32)
    d={'\\':r'\textbackslash{}','{':r'\{','}':r'\}','$':r'\$','&':r'\&','#':r'\#','%':r'\%','_':r'\_','^':r'\textasciicircum{}','~':r'\textasciitilde{}'}
    return ''.join(d.get(ch,ch) for ch in s)

def line4(line):
    if not line.strip():return ''
    raw=line.strip()
    if re.match(r'^第.{1,8}章',unicodedata.normalize('NFKC',raw)):
      return r'\subsection*{'+esc(raw)+'}'
    n=len(line)-len(line.lstrip(' '))
    return r'\noindent\hspace*{'+f'{min(n*0.65,18):.1f}'+'mm}'+esc(raw)+r'\par'

def core4():
  reader=PdfReader(src4)
  s=strip_style(tex4.read_text())
  chunks=re.split(r'\\section\*\{Original page (\d+)\}',s)
  assert len(chunks)==123
  for n in range(1,62):
    have=[line for line in chunks[2*n].splitlines() if line.startswith((r'\noindent\hspace*',r'\subsection*'))]
    want=[line4(line) for line in reader.pages[n-1].extract_text(extraction_mode='layout').splitlines()]
    want=[line.translate(str.maketrans({'⻛':'风','⻓':'长','⻉':'贝','⻆':'角','⻅':'见','⺠':'民','⻢':'马','⻔':'门'})) for line in want if line]
    diffs=[(tag,i1,i2,j1,j2) for tag,i1,i2,j1,j2 in SequenceMatcher(None,want,have).get_opcodes() if tag!='equal']
    print('C4',n,len(want),len(have),len(diffs))
    for tag,i1,i2,j1,j2 in diffs:
      print(' ',tag,'SOURCE',repr(want[i1:i2]),'TEX',repr(have[j1:j2]))
    assert not diffs, ('C4', n)

core3();core4()
