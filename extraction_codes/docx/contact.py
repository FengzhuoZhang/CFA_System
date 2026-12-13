from PIL import Image, ImageOps, ImageDraw
from pathlib import Path
import sys, re
folder=Path(sys.argv[1]); out=Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
imgs=sorted(folder.glob('image*'), key=lambda p:int(re.search(r'(\d+)',p.stem).group(1)))
cols=2; cw=900; ch=235; rows=6
for offset in range(0,len(imgs),cols*rows):
    sheet=Image.new('RGB',(cols*cw,rows*ch),'#eeeeee'); d=ImageDraw.Draw(sheet)
    for j,p in enumerate(imgs[offset:offset+cols*rows]):
        im=Image.open(p).convert('RGB'); im.thumbnail((cw-24,ch-45),Image.Resampling.LANCZOS)
        x=(j%cols)*cw+12; y=(j//cols)*ch+30
        sheet.paste(im,(x,y)); d.text((x,y-24),f'{p.name}  {Image.open(p).size}',fill='black')
    sheet.save(out/f'sheet_{offset//(cols*rows)+1}.jpg',quality=92)
