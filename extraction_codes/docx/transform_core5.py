from pathlib import Path
from postprocess_docx import postprocess
ROOT = Path(__file__).resolve().parents[2]
p=Path('/tmp/cfa_docx_conversion/core5/out.tex')
chunks=p.read_text().split('\n\n')
for i in range(len(chunks)-1,-1,-1):
    if '/tmp/cfa_docx_conversion/core5/media/image' in chunks[i]:
        if 'image2.png' in chunks[i] and 'Original table layout' in chunks[i-1]:
            del chunks[i-1:i+1]
        else:
            del chunks[i]
output='\n\n'.join(chunks)
if '/tmp/cfa_docx_conversion/core5/media/' in output: raise RuntimeError('unconverted image')
output = postprocess(output)
output = output.replace('12. A i\n\ns correct.', '12. A is correct.', 1)
(ROOT / 'extracted_files' / 'Core5：Ethical and ProfessionalStandards题库.tex').write_text(output)
print('Core 5:',len(output),'chars')
