# "Emma & Bailey's Amazing 2026" coloring book: page layout (runs in the Higgsfield sandbox, ~/y2026).
#   raw/p1..p30.png = line art (GPT Image 2.6, 880x1168), raw/p100.png = color cover art, captions.json = titles/captions.
#   python3 build.py -> pages/p-000.png (color cover) .. p-033.png, book.pdf (34 pages, letter, 300 dpi)
import json, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, M = 2550, 3300, 150
FB = '/usr/share/fonts/truetype/higgsfield/Montserrat-ExtraBold.ttf'
FR = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
font = lambda f, s: ImageFont.truetype(f, s)
CAP = {c['n']: c for c in json.load(open('captions.json'))}
os.makedirs('pages', exist_ok=True)


def wrap(d, text, f, width):
    lines, cur = [], ''
    for w in text.split():
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=f) <= width: cur = t
        else: lines.append(cur); cur = w
    return lines + [cur]


def center(d, y, text, f, fill=0, **kw):
    d.text(((W - d.textlength(text, font=f)) / 2, y), text, font=f, fill=fill, **kw)


def lineart(src, box_w, box_h):
    im = Image.open(src).convert('L')
    s = min(box_w / im.width, box_h / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS).filter(ImageFilter.SMOOTH)
    return im.point(lambda v: 255 if v > 150 else 0)


def page(n):
    c = CAP[n]; pg = Image.new('L', (W, H), 255); d = ImageDraw.Draw(pg)
    ft = font(FB, 120)
    while d.textlength(c['title'], font=ft) > W - 2 * M: ft = font(FB, ft.size - 6)
    center(d, M + 10, c['title'], ft)
    fc = font(FR, 62); bw = W - 2 * M - 100; cl = wrap(d, c['caption'], fc, bw)
    while bw > 600 and len(wrap(d, c['caption'], fc, bw - 20)) == len(cl): bw -= 20   # balance the lines
    cl = wrap(d, c['caption'], fc, bw)
    cap_top = H - M - 70 - len(cl) * 84
    art = lineart(f'raw/p{n}.png', W - 2 * M, cap_top - (M + 190) - 50)
    pg.paste(art, ((W - art.width) // 2, M + 190 + (cap_top - 50 - (M + 190) - art.height) // 2))
    for i, t in enumerate(cl): center(d, cap_top + i * 84, t, fc)
    if n == 30:   # inside the empty banner (Joseph: "HAPPY NEW YEAR 2027")
        center(d, 490, 'HAPPY NEW YEAR', font(FB, 100), fill=255, stroke_width=7, stroke_fill=0)
        center(d, 602, '2027!', font(FB, 100), fill=255, stroke_width=7, stroke_fill=0)
    center(d, H - M - 40, str(n), font(FR, 46))
    return pg


def stars(d, pts):
    import math
    for (x, y, r) in pts:
        p = [(x + (r if i % 2 == 0 else r * .45) * math.cos(math.pi / 2 + i * math.pi / 5),
              y - (r if i % 2 == 0 else r * .45) * math.sin(math.pi / 2 + i * math.pi / 5)) for i in range(10)]
        d.polygon(p, outline=0, width=9)


def outline_text(d, y, text, f):
    center(d, y, text, f, fill=255, stroke_width=9, stroke_fill=0)


def title_page():
    pg = Image.new('L', (W, H), 255); d = ImageDraw.Draw(pg)
    center(d, 700, "Emma & Bailey's", font(FB, 150))
    outline_text(d, 900, 'AMAZING 2026', font(FB, 300))
    center(d, 1300, 'A Year Around the World', font(FB, 120))
    center(d, 1500, 'Special New Year 2027 Edition', font(FR, 80))
    stars(d, [(500, 2150, 150), (1275, 2050, 190), (2050, 2150, 150), (850, 2550, 110), (1700, 2550, 110)])
    center(d, 2950, 'Dog Lovers', font(FB, 80))
    return pg


def belongs_page():
    pg = Image.new('L', (W, H), 255); d = ImageDraw.Draw(pg)
    d.rounded_rectangle((M, M, W - M, H - M), radius=120, outline=0, width=14)
    center(d, 1150, 'This book belongs to', font(FB, 140))
    d.line((450, 1700, W - 450, 1700), fill=0, width=10)
    stars(d, [(450, 500, 130), (W - 450, 500, 130), (450, H - 600, 130), (W - 450, H - 600, 130), (1275, 2300, 200)])
    return pg


def memory_page():
    pg = Image.new('L', (W, H), 255); d = ImageDraw.Draw(pg)
    center(d, M + 10, 'My best memory of 2026 was...', font(FB, 110))
    for y in (480, 640, 800): d.line((M + 50, y, W - M - 50, y), fill=0, width=6)
    center(d, 960, 'Draw it here!', font(FR, 70))
    d.rounded_rectangle((M + 50, 1080, W - M - 50, 2850), radius=60, outline=0, width=10)
    center(d, 2930, 'My wish for 2027 is...', font(FB, 80))
    d.line((M + 50, H - M - 20, W - M - 50, H - M - 20), fill=0, width=6)
    return pg


def cover():
    im = Image.open('raw/p100.png').convert('RGB').resize((W, H), Image.LANCZOS); d = ImageDraw.Draw(im)
    gold, ink = (255, 216, 74), (22, 40, 110)
    for y, t, s, fill in ((150, "Emma & Bailey's", 150, (255, 255, 255)), (330, 'AMAZING 2026', 285, gold),
                          (650, 'A Year Around the World', 115, (255, 255, 255))):
        center(d, y, t, font(FB, s), fill=fill, stroke_width=max(8, s // 18), stroke_fill=ink)
    f = font(FB, 66); t = 'Special New Year 2027 Edition'; tw = d.textlength(t, font=f)
    d.rounded_rectangle(((W - tw) / 2 - 50, 820, (W + tw) / 2 + 50, 940), radius=60, fill=(214, 40, 90), outline=(255, 255, 255), width=6)
    center(d, 840, t, f, fill=(255, 255, 255))
    t = 'AMAZING 2026 COLORING BOOK'; f = font(FB, 80)   # Joseph: "add the amazing 2026 at the footer of the book cover"
    center(d, H - 210, t, f, fill=gold, stroke_width=7, stroke_fill=ink)   # gold (Joseph)
    return im


pages = [cover(), title_page(), belongs_page()] + [page(n) for n in range(1, 31)] + [memory_page()]
for i, p in enumerate(pages):
    p.save(f'pages/p-{i:03d}.png') if i else p.save('pages/p-000.png')
out = [pages[0]] + [p.convert('1', dither=Image.NONE) for p in pages[1:]]
out[0].save('book.pdf', save_all=True, append_images=out[1:], resolution=300)
pages[0].save('cover.jpg', quality=90)
print(len(pages), 'pages')
