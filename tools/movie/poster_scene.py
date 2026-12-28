#!/usr/bin/env python3
"""Free poster gift starring the child from their own movie (Joseph, 2026-12-28: "The free poster that we give to them
should have their child from the movie in it").

    python3 tools/movie/poster_scene.py NAME "LINE1|LINE2|..." OUT.pdf SCENE1.jpg [SCENE2.jpg ...]

LINEn is the bottom line for page n ("with Emma and Bailey", or "with Emma, Bailey and Pip" when Pip is in it); one line
for all pages is fine too.

Each SCENE is a finished movie picture (sharpened first with the studio's upscale, 1 credit), kept in its full tall shape
so nobody is cropped. The child's name goes across the top in big outlined letters and the line under it at the bottom,
drawn here so the name is always spelled right. One page per scene; also saves OUT-1.jpg, OUT-2.jpg ... for checking.
Attach with the order's "poster" gift (a PDF is fine: the movie page offers it as a download).
"""
import os, sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, 'fonts', 'LuckiestGuy.ttf')
W = 2400  # 9 x 16 in at about 267 dpi


def fit(d, text, size, maxw):
    f = ImageFont.truetype(FONT, size)
    while d.textlength(text, font=f) > maxw and size > 40:
        size -= 6; f = ImageFont.truetype(FONT, size)
    return f


def page(name, line, src):
    im = Image.open(src).convert('RGB')
    im = im.resize((W, round(im.height * W / im.width)), Image.LANCZOS)
    H = im.height
    # soft dark fades top and bottom so the letters read on any picture
    shade = Image.new('L', (1, H))
    for y in range(H):
        t = max(0, 1 - y / (H * 0.22), (y - H * 0.84) / (H * 0.16))
        shade.putpixel((0, y), int(150 * min(1, t)))
    im = Image.composite(Image.new('RGB', im.size, (20, 14, 8)), im, shade.resize(im.size))
    d = ImageDraw.Draw(im)
    f = fit(d, name, 440, W - 240)
    d.text((W // 2, int(H * 0.085)), name, font=f, anchor='mm', fill=(255, 210, 80), stroke_width=22, stroke_fill=(40, 25, 10))
    f2 = fit(d, line, 150, W - 260)
    d.text((W // 2, int(H * 0.93)), line, font=f2, anchor='mm', fill='white', stroke_width=12, stroke_fill=(40, 25, 10))
    return im


def main():
    if len(sys.argv) < 5:
        sys.exit(__doc__)
    name, line, out, srcs = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:]
    lines = line.split('|'); lines += [lines[-1]] * (len(srcs) - len(lines))
    pages = [page(name, l, s) for l, s in zip(lines, srcs)]
    for i, p in enumerate(pages, 1):
        p.save(f'{os.path.splitext(out)[0]}-{i}.jpg', quality=92)
    pages[0].save(out, save_all=True, append_images=pages[1:], resolution=W / 9)
    print(f'saved {out} ({len(pages)} pages, {pages[0].width}x{pages[0].height})')


if __name__ == '__main__':
    main()
