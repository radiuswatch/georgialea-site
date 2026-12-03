# Ad slideshows for Dog Lovers: out-ads/<post>/<tt|ig>-NN.html  (TikTok 1080x1920, Instagram 1080x1350). render-slides.cjs -> .jpg
import os, html
from books import BOOKS
H = os.path.dirname(os.path.abspath(__file__)); e = html.escape
FONTS = 'https://fonts.googleapis.com/css2?family=Fredoka:wght@500;700&family=Nunito:wght@700;800;900&display=block'
HOOK = {1: 'Coloring that feels like a warm blanket 🐾', 2: 'Your dog\'s breed… as a mandala ✨', 3: 'For everyone who loves a golden 💛',
        4: 'Big, easy puppy pages for little hands 🖍️', 5: 'What dogs do when we\'re not home 😂'}
PICK = {1: (1, 4, 12), 2: (1, 9, 17), 3: (2, 8, 21), 4: (1, 6, 14), 5: (1, 3, 11)}
def page(w, h, body, bg):
    return (f'<!doctype html><html><head><meta charset="utf-8"><link href="{FONTS}" rel="stylesheet"><style>*{{margin:0;box-sizing:border-box}}'
            f'body{{width:{w}px;height:{h}px;overflow:hidden;background:{bg};font-family:Nunito;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:60px;gap:36px}}'
            f'.t{{font:800 {64 if h>1500 else 54}px/1.15 Fredoka;color:#fff;text-shadow:0 4px 18px rgba(0,0,0,.35)}}.s{{font:800 38px/1.3 Nunito;color:#fff;opacity:.95}}'
            f'.card{{background:#fff;border-radius:28px;padding:26px;box-shadow:0 18px 50px rgba(0,0,0,.35)}}.ai{{position:absolute;bottom:34px;left:0;right:0;font:700 24px Nunito;color:#fff;opacity:.75}}'
            f'.pill{{display:inline-block;background:#fff;color:#1b1530;border-radius:99px;padding:18px 42px;font:900 40px Nunito}}</style></head><body>{body}'
            f'<div class="ai">AI-generated art · Dog Lovers</div></body></html>')
def img(p, mh): return f'<img src="file://{H}/{p}" style="max-height:{mh}px;max-width:100%;display:block;border-radius:14px">'
posts = []
# 0: intro, all five books
posts.append(('0-intro', '#3b2a6b', [
    ('<div class="t">5 new dog coloring books 🐶🎨</div><div class="s">40 original pages in each one</div>' + '<div style="display:flex;flex-wrap:wrap;gap:18px;justify-content:center">'
     + ''.join(img(f'store/item-{b["id"]}.jpg', 0).replace('max-height:0px', 'height:{H5}px') for b in BOOKS) + '</div>')]
    + [(f'<div class="t">{e(b["title"])}</div><div class="s">{e(b["sub"])}</div>' + img(f'store/item-{b["id"]}.jpg', '{BIG}')) for b in BOOKS]
    + ['<div class="t">Print at home 🖨️</div><div class="s">$9.99 each · instant PDF download<br>One design per page</div><div class="pill">The link is in my bio</div>']))
for b in BOOKS:
    n = b['n']; acc = b['accent'] if n != 2 else '#1d2560'
    sl = [f'<div class="t">{e(HOOK[n])}</div>' + img(f'store/item-{b["id"]}.jpg', '{BIG}')]
    for k in PICK[n]: sl.append(f'<div class="card">{img(f"pages/{n*100+k}.png", "{PG}")}</div><div class="s">Page {k} of 40 · {e(b["title"])}</div>')
    sl.append(f'<div class="t">{e(b["title"])}</div><div class="s">40 original designs · print at home<br>$9.99 instant PDF download</div><div class="pill">The link is in my bio</div>')
    posts.append((f'{n}-{b["slug"]}', acc, sl))
for name, bg, sl in posts:
    d = os.path.join(H, 'out-ads', name); os.makedirs(d, exist_ok=True)
    for fmt, w, h in (('tt', 1080, 1920), ('ig', 1080, 1350)):
        for i, body in enumerate(sl, 1):
            body = body.replace('{BIG}', str(1180 if h > 1500 else 820)).replace('{PG}', str(1300 if h > 1500 else 900)).replace('{H5}', str(400 if h > 1500 else 330))
            open(os.path.join(d, f'{fmt}-{i:02d}.html'), 'w').write(page(w, h, body, bg))
print(len(posts), 'posts')
