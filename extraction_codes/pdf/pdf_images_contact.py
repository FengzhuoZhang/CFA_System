import os, sys, json, math
from pypdf import PdfReader
from PIL import Image, ImageOps, ImageDraw, ImageFont

src, prefix, out_dir = sys.argv[1:]
os.makedirs(out_dir, exist_ok=True)
r = PdfReader(src)
records = []
for pi, page in enumerate(r.pages, 1):
    for ii, im in enumerate(page.images, 1):
        name = f'{prefix}_p{pi:03d}_i{ii}.png'
        path = os.path.join(out_dir, name)
        im.image.convert('RGB').save(path)
        records.append({'page':pi, 'index':ii, 'filename':name, 'size':im.image.size, 'xobj':im.name})
with open(os.path.join(out_dir, f'{prefix}_inventory.json'), 'w') as f:
    json.dump(records, f, ensure_ascii=False, indent=2)

thumb_w, thumb_h = 320, 220
cols, rows = 4, 4
for si in range(math.ceil(len(records)/(cols*rows))):
    sheet = Image.new('RGB', (cols*thumb_w, rows*thumb_h), 'white')
    draw = ImageDraw.Draw(sheet)
    for cell, rec in enumerate(records[si*cols*rows:(si+1)*cols*rows]):
        im = Image.open(os.path.join(out_dir, rec['filename']))
        im.thumbnail((thumb_w-16, thumb_h-42))
        x = (cell%cols)*thumb_w
        y = (cell//cols)*thumb_h
        sheet.paste(im, (x+(thumb_w-im.width)//2, y+28))
        draw.text((x+4,y+2), rec['filename'], fill='black')
        draw.rectangle((x,y,x+thumb_w-1,y+thumb_h-1), outline='#888')
    sheet.save(os.path.join(out_dir, f'{prefix}_sheet_{si+1:02d}.jpg'), quality=85)
print(len(r.pages),len(records),math.ceil(len(records)/(cols*rows)))
