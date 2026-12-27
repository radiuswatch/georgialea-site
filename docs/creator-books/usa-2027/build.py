# USA 2027 coloring book series: page layout (runs locally; based on year-2026/build.py).
#   python3 build.py <slug> <work dir>
#   <work>/raw/<slug>/p1.jpg..pN.jpg = line art (Spark GPT Image 2, 1024x1024), <work>/raw/covers/<slug>.jpg = color cover art,
#   books/<slug>.json = titles and captions (from content.py).
#   -> <work>/out/<slug>/pages/p-000.png (color cover) .., digital.pdf (store PDF, letter, 300 dpi), cover.jpg
# Font: Montserrat (OFL, github.com/google/fonts ofl/montserrat), path in $MONTSERRAT; captions DejaVu Sans.
import json, math, os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
SLUG, WORK = sys.argv[1], sys.argv[2]
B = json.load(open(f'{HERE}/books/{SLUG}.json'))
OUT = f'{WORK}/out/{SLUG}'; os.makedirs(f'{OUT}/pages', exist_ok=True)
W, H, M = 2550, 3300, 150
FM = os.environ.get('MONTSERRAT', f'{WORK}/../fonts/Montserrat.ttf')
FR = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'


def fb(s):
    f = ImageFont.truetype(FM, s); f.set_variation_by_name('ExtraBold'); return f


def fr(s): return ImageFont.truetype(FR, s)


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


def page(p):
    pg = Image.new('L', (W, H), 255); d = ImageDraw.Draw(pg)
    ft = fb(120)
    while d.textlength(p['title'], font=ft) > W - 2 * M: ft = fb(ft.size - 6)
    center(d, M + 10, p['title'], ft)
    fc = fr(60); bw = W - 2 * M - 100; cl = wrap(d, p['caption'], fc, bw)
    while bw > 600 and len(wrap(d, p['caption'], fc, bw - 20)) == len(cl): bw -= 20   # balance the lines
    cl = wrap(d, p['caption'], fc, bw)
    cap_top = H - M - 70 - len(cl) * 82
    top = M + 190
    art = lineart(f"{WORK}/raw/{SLUG}/p{p['n']}.jpg", W - 2 * M, cap_top - top - 50)
    pg.paste(art, ((W - art.width) // 2, top + (cap_top - 50 - top - art.height) // 2))
    for i, t in enumerate(cl): center(d, cap_top + i * 82, t, fc)
    center(d, H - M - 40, str(p['n']), fr(46))
    return pg


def stars(d, pts, width=9):
    for (x, y, r) in pts:
        q = [(x + (r if i % 2 == 0 else r * .45) * math.cos(math.pi / 2 + i * math.pi / 5),
              y - (r if i % 2 == 0 else r * .45) * math.sin(math.pi / 2 + i * math.pi / 5)) for i in range(10)]
        d.polygon(q, outline=0, width=width)


def title_page():
    pg = Image.new('L', (W, H), 255); d = ImageDraw.Draw(pg)
    center(d, 650, "Emma & Bailey's", fb(150))
    center(d, 860, 'USA 2027', fb(330), fill=255, stroke_width=10, stroke_fill=0)
    ft = fb(130)
    while d.textlength(B['sub'], font=ft) > W - 2 * M: ft = fb(ft.size - 6)
    center(d, 1300, B['sub'], ft)
    center(d, 1500, f"{len(B['pages'])} pages to color", fr(80))
    stars(d, [(500, 2150, 150), (1275, 2050, 190), (2050, 2150, 150), (850, 2550, 110), (1700, 2550, 110)])
    center(d, 2950, 'Dog Lovers', fb(80))
    return pg


def belongs_page():
    pg = Image.new('L', (W, H), 255); d = ImageDraw.Draw(pg)
    d.rounded_rectangle((M, M, W - M, H - M), radius=120, outline=0, width=14)
    center(d, 1150, 'This book belongs to', fb(140))
    d.line((450, 1700, W - 450, 1700), fill=0, width=10)
    stars(d, [(450, 500, 130), (W - 450, 500, 130), (450, H - 600, 130), (W - 450, H - 600, 130), (1275, 2300, 200)])
    return pg


def end_page():
    t, sub = B['end']
    pg = Image.new('L', (W, H), 255); d = ImageDraw.Draw(pg)
    center(d, M + 10, t, fb(120))
    fs = fr(66)
    for i, line in enumerate(wrap(d, sub, fs, W - 2 * M - 200)): center(d, M + 220 + i * 90, line, fs)
    d.rounded_rectangle((M + 50, 600, W - M - 50, 2850), radius=60, outline=0, width=10)
    center(d, 2930, 'My name:', fb(80))
    d.line((M + 50, H - M - 20, W - M - 50, H - M - 20), fill=0, width=6)
    return pg


def cover():
    im = Image.open(f'{WORK}/raw/covers/{SLUG}.jpg').convert('RGB')
    s = max(W / im.width, H / im.height)
    im = im.resize((math.ceil(im.width * s), math.ceil(im.height * s)), Image.LANCZOS)
    im = im.crop(((im.width - W) // 2, im.height - H, (im.width - W) // 2 + W, im.height))   # keep the bottom (Emma and Bailey); the title sits on the sky
    d = ImageDraw.Draw(im)
    red, ink, white = (214, 40, 58), (16, 34, 96), (255, 255, 255)
    center(d, 140, "Emma & Bailey's", fb(150), fill=white, stroke_width=9, stroke_fill=ink)
    center(d, 320, 'USA 2027', fb(300), fill=red, stroke_width=16, stroke_fill=white)
    ft = fb(120)
    while d.textlength(B['sub'], font=ft) > W - 2 * M: ft = fb(ft.size - 6)
    center(d, 660, B['sub'], ft, fill=white, stroke_width=8, stroke_fill=ink)
    t = f"{len(B['pages'])} PAGES TO COLOR"; f = fb(66); tw = d.textlength(t, font=f)
    d.rounded_rectangle(((W - tw) / 2 - 50, 830, (W + tw) / 2 + 50, 950), radius=60, fill=ink, outline=white, width=6)
    center(d, 850, t, f, fill=white)
    center(d, H - 210, 'USA 2027 COLORING BOOK', fb(80), fill=white, stroke_width=7, stroke_fill=ink)
    return im


pages = [cover(), title_page(), belongs_page()] + [page(p) for p in B['pages']] + [end_page()]
for i, p in enumerate(pages): p.save(f'{OUT}/pages/p-{i:03d}.png')
out = [pages[0]] + [p.convert('1', dither=Image.NONE) for p in pages[1:]]
out[0].save(f'{OUT}/digital.pdf', save_all=True, append_images=out[1:], resolution=300)
pages[0].save(f'{OUT}/cover.jpg', quality=90)
print(SLUG, len(pages), 'pages ->', f'{OUT}/digital.pdf')
