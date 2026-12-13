from PIL import Image, ImageDraw
from pathlib import Path
import re
folder=Path('/tmp/pw_images'); out=Path('/tmp/cfa_docx_conversion/pw_sheets');out.mkdir(exist_ok=True)
pages={95,97,99,100,101,113,114,115,116,117,118,119,125,130,131}
files=sorted((p for p in folder.glob('pw_p*_i*.png') if int(re.search(r'_p(\d+)_',p.name).group(1)) in pages),key=lambda p:(int(re.search(r'_p(\d+)_',p.name).group(1)),int(re.search(r'_i(\d+)',p.name).group(1))))
cols=2;cw=1000;ch=280;rows=5
for offset in range(0,len(files),cols*rows):
    sheet=Image.new('RGB',(cols*cw,rows*ch),'#eeeeee');d=ImageDraw.Draw(sheet)
    for j,p in enumerate(files[offset:offset+cols*rows]):
        src=Image.open(p);im=src.convert('RGB');im.thumbnail((cw-24,ch-43),Image.Resampling.LANCZOS)
        x=(j%cols)*cw+12;y=(j//cols)*ch+30
        sheet.paste(im,(x,y));d.text((x,y-24),f'{p.name} {src.size}',fill='black')
    sheet.save(out/f'sheet_{offset//(cols*rows)+1}.jpg',quality=94)
print(len(files),'images',len(list(out.glob('*.jpg'))),'sheets')
