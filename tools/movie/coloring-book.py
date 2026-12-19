#!/usr/bin/env python3
"""Free gift with every movie: a personalized Emma and Bailey coloring book (PDF, US Letter, print at home).

    python3 tools/movie/coloring-book.py NAME OUT.pdf PAGE1.png PAGE2.png ...  [--font LuckiestGuy.ttf]

PAGE*.png are black-and-white line-art pages (2:3 portrait), made per order with gpt_image_2_6 from the child's
order photo plus the Emma and Bailey references, using PAGE_PROMPT below (one scene per page, taken from the
adventure's story). Page 1 is the cover (the child, Emma and Bailey waving). The title is drawn here, not by the
image model, so the child's name is always spelled right.
Cost: 1 credit per page (8 pages = 8 credits per order). The finished PDF goes up with
`producer.sh gift KEY coloring OUT.pdf` before `producer.sh deliver`.
"""
import sys
from PIL import Image, ImageDraw, ImageFont, ImageOps

PAGE_PROMPT = ("Children's coloring book page, clean bold black outlines on pure white, no shading, no gray, no color, "
               "no filled black areas, simple shapes a 5-year-old can color, wide margins, whole scene inside the page. "
               "{scene} The child looks like the child in the photo reference (same face shape, hair style and length), "
               "as a friendly cartoon. Emma (braids with hair ties, cardigan, plaid skirt) and her fluffy Cavapoo puppy "
               "Bailey as in the references. No text, no letters, no border.")

DPI = 150
W, H = int(8.5 * DPI), int(11 * DPI)  # US Letter


def font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', size)


def line_art(p):
    """Force pure black-and-white line art (removes any gray the model added)."""
    im = ImageOps.grayscale(Image.open(p))
    return im.point(lambda v: 255 if v > 165 else 0).convert('RGB')


def place(page, art, top, bottom):
    box_w, box_h = W - 2 * 60, bottom - top
    s = min(box_w / art.width, box_h / art.height)
    art = art.resize((int(art.width * s), int(art.height * s)), Image.LANCZOS)
    page.paste(art, ((W - art.width) // 2, top + (box_h - art.height) // 2))


def main():
    args = sys.argv[1:]
    fpath = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
    if '--font' in args:
        i = args.index('--font'); fpath = args[i + 1]; del args[i:i + 2]
    name, out, pages = args[0], args[1], args[2:]
    if not pages:
        sys.exit(__doc__)
    small = font('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 22)
    sheets = []
    for n, p in enumerate(pages):
        page = Image.new('RGB', (W, H), 'white'); d = ImageDraw.Draw(page)
        if n == 0:  # cover: outlined title letters so the title can be colored too
            for row, (txt, size) in enumerate([(f"{name}'s", 110), ('Coloring Adventure', 82)]):
                f = font(fpath, size)
                while d.textlength(txt, font=f) > W - 120:
                    size -= 4; f = font(fpath, size)
                d.text((W // 2, 120 + row * 125), txt, font=f, anchor='mm', fill='white', stroke_width=5, stroke_fill='black')
            d.text((W // 2, 300), 'with Emma and Bailey', font=font(fpath, 44), anchor='mm', fill='black')
            place(page, line_art(p), 350, H - 90)
        else:
            place(page, line_art(p), 60, H - 90)
        d.text((W // 2, H - 45), f"{name}'s Coloring Adventure · Emma and Bailey · page {n + 1}", font=small, anchor='mm', fill='#888')
        sheets.append(page)
    sheets[0].save(out, save_all=True, append_images=sheets[1:], resolution=DPI)
    print(f'saved {out} ({len(sheets)} pages)')


if __name__ == '__main__':
    main()
