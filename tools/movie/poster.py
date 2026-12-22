#!/usr/bin/env python3
"""Free gift with every movie: a personalized Emma and Bailey poster (printable JPG, 8x10 in at 300 dpi = 2400x3000).

    python3 tools/movie/poster.py NAME OUT.jpg [ART.png]

ART is one of the ready-made poster artworks in tools/movie/posters/ (picked at random when left out). Each artwork has
open sky in its top quarter; this script writes "NAME" there in big outlined letters with "with Emma and Bailey" under it,
so the child's name is always spelled right and no credits are spent per order.
Attach with `producer.sh gift KEY poster OUT.jpg` before `producer.sh deliver`.
"""
import os, random, sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, 'fonts', 'LuckiestGuy.ttf')
W, H = 2400, 3000


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    name, out = sys.argv[1].strip(), sys.argv[2]
    art = sys.argv[3] if len(sys.argv) > 3 else random.choice(
        sorted(os.path.join(HERE, 'posters', f) for f in os.listdir(os.path.join(HERE, 'posters')) if f.endswith(('.jpg', '.png'))))
    im = Image.open(art).convert('RGB')
    s = max(W / im.width, H / im.height)  # cover-crop to 4:5
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    im = im.crop(((im.width - W) // 2, 0, (im.width - W) // 2 + W, H))
    d = ImageDraw.Draw(im)
    size = 420
    f = ImageFont.truetype(FONT, size)
    while d.textlength(name.upper(), font=f) > W - 300:
        size -= 10; f = ImageFont.truetype(FONT, size)
    d.text((W // 2, 300 + size // 2), name.upper(), font=f, anchor='mm', fill='#ffd54a', stroke_width=22, stroke_fill='#1b2340')
    f2 = ImageFont.truetype(FONT, 150)
    d.text((W // 2, 360 + size + 80), 'with Emma and Bailey', font=f2, anchor='mm', fill='white', stroke_width=14, stroke_fill='#1b2340')
    im.save(out, quality=92, dpi=(300, 300))
    print(f'saved {out} from {os.path.basename(art)}')


if __name__ == '__main__':
    main()
