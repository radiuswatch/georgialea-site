# Cat Lovers posters (same format as the Dog Lovers posters): raw/<801|802>.png are the 4096x4096 upscales of jobs 701/702.
# -> posters/poster-N.pdf (page 1: full 4096 poster at 300 dpi; page 2: letter-size print page),
#    posters/up/store/item-clposterN.jpg + prev-clposterN-1..2.jpg (marked PREVIEW)
import os
from PIL import Image, ImageDraw, ImageFont
POSTERS = [(1, 801, 'Yarn Chase', 'Two kittens and a ball of yarn'),
           (2, 802, 'Garden Frolic', 'Three kittens playing in the flowers')]
B = '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'
R = '/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf'
os.makedirs('posters/up/store', exist_ok=True)

def mark(im):
    im = im.convert('RGBA'); W, H = im.size
    t = Image.new('RGBA', (W * 2, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(t)
    d.text((W, 150), 'PREVIEW', font=ImageFont.truetype(B, 170), fill=(255, 255, 255, 110), anchor='mm'); t = t.rotate(52, expand=True)
    im.alpha_composite(t, ((W - t.width) // 2, (H - t.height) // 2)); return im.convert('RGB')

for n, src, title, sub in POSTERS:
    big = Image.open('raw/%d.png' % src).convert('RGB'); assert big.size == (4096, 4096)
    big.save('posters/cat-lovers-poster-%d.jpg' % n, quality=92)
    pg = Image.new('RGB', (2550, 3300), 'white'); d = ImageDraw.Draw(pg)
    d.text((1275, 210), title, font=ImageFont.truetype(B, 100), fill='#1b1b1b', anchor='mm')
    pg.paste(big.resize((2250, 2250), Image.LANCZOS), (150, 360))
    d.text((1275, 2830), 'Letter size (8.5 x 11 in). Print at 100% on photo or heavy paper.', font=ImageFont.truetype(R, 50), fill='#333', anchor='mm')
    d.text((1275, 2910), 'Page 1 is the full 4096 x 4096 poster: sharp up to about 14 x 14 in.', font=ImageFont.truetype(R, 50), fill='#333', anchor='mm')
    d.text((1275, 3060), 'Cat Lovers · AI-generated art · personal use only', font=ImageFont.truetype(R, 38), fill='#777', anchor='mm')
    big.save('posters/poster-%d.pdf' % n, 'PDF', resolution=300, save_all=True, append_images=[pg], quality=90,
             title='Cat Lovers poster: ' + title, author='Cat Lovers')
    i = 'clposter%d' % n; sm = big.resize((900, 900), Image.LANCZOS)
    sm.save('posters/up/store/item-%s.jpg' % i, quality=86)
    mark(sm).save('posters/up/store/prev-%s-1.jpg' % i, quality=84)
    mark(pg.resize((900, 1165), Image.LANCZOS)).save('posters/up/store/prev-%s-2.jpg' % i, quality=84)
print('ok')
