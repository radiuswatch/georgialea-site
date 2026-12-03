# Store pictures for each book: item-<id>.jpg (front cover) and prev-<id>-1..5.jpg (cover + 4 pages, marked PREVIEW).
# Needs out/<n>-<slug>/front-hi.png from render.cjs and pages/ from prep.py.  ->  store/
from PIL import Image, ImageDraw, ImageFont
import os, subprocess
from books import BOOKS
os.makedirs('store', exist_ok=True)
FONT = '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'
def mark(path):
    im = Image.open(path).convert('RGBA'); W, H = im.size
    t = Image.new('RGBA', (W * 2, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(t)
    d.text((W, 150), 'PREVIEW', font=ImageFont.truetype(FONT, 170), fill=(200, 30, 30, 70), anchor='mm'); t = t.rotate(52, expand=True)
    im.alpha_composite(t, ((W - t.width) // 2, (H - t.height) // 2)); im.convert('RGB').save(path, quality=84)
for b in BOOKS:
    i = b['id']; f = Image.open('out/%d-%s/front-hi.png' % (b['n'], b['slug'])).convert('RGB')
    f = f.resize((900, int(900 * f.height / f.width)), Image.LANCZOS)
    f.save('store/item-%s.jpg' % i, quality=86); f.save('store/prev-%s-1.jpg' % i, quality=86)
    for k, p in enumerate((1, 10, 20, 30), 2):
        pg = Image.open('pages/%d.png' % (b['n'] * 100 + p)).convert('L').resize((745, 998), Image.LANCZOS)
        c = Image.new('RGB', (850, 1100), 'white'); c.paste(pg, (52, 51)); c.resize((900, 1165), Image.LANCZOS).save('store/prev-%s-%d.jpg' % (i, k), quality=82)
    for k in range(1, 6): mark('store/prev-%s-%d.jpg' % (i, k))
