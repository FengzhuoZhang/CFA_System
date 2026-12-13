from PIL import Image,ImageDraw
from pathlib import Path
import sys
prefix=sys.argv[1]
folder=Path(__file__).resolve().parents[2]/'extracted_files'/'pictures';out=Path('/tmp/cfa_docx_conversion/pdf_pics_sheets')/prefix;out.mkdir(parents=True,exist_ok=True)
files=sorted(folder.glob(prefix+'*'))
cols=2;cw=900;ch=320;rows=4
for offset in range(0,len(files),cols*rows):
    sheet=Image.new('RGB',(cols*cw,rows*ch),'#eeeeee');d=ImageDraw.Draw(sheet)
    for j,p in enumerate(files[offset:offset+cols*rows]):
        src=Image.open(p);im=src.convert('RGB');im.thumbnail((cw-24,ch-44),Image.Resampling.LANCZOS)
        x=(j%cols)*cw+12;y=(j//cols)*ch+30
        sheet.paste(im,(x,y));d.text((x,y-24),f'{p.name} {src.size}',fill='black')
    sheet.save(out/f'sheet_{offset//(cols*rows)+1}.jpg',quality=90)
print(prefix,len(files),len(list(out.glob('*.jpg'))))
