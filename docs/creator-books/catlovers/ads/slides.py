# Cat Lovers TikTok slideshows (1080x1920): out/<post>/NN.html, rendered to .jpg by render.cjs. No prices in ads.
import os, html
S = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); e = html.escape
FONTS = 'https://fonts.googleapis.com/css2?family=Fredoka:wght@500;700&family=Nunito:wght@700;800;900&display=block'
def page(body, bg):
    return (f'<!doctype html><html><head><meta charset="utf-8"><link href="{FONTS}" rel="stylesheet"><style>*{{margin:0;box-sizing:border-box}}'
      f'body{{width:1080px;height:1920px;overflow:hidden;background:{bg};font-family:Nunito;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:60px;gap:36px}}'
      '.t{font:800 64px/1.15 Fredoka;color:#fff;text-shadow:0 4px 18px rgba(0,0,0,.35)}.s{font:800 38px/1.3 Nunito;color:#fff;opacity:.95}'
      '.card{background:#fff;border-radius:28px;padding:26px;box-shadow:0 18px 50px rgba(0,0,0,.35)}.ai{position:absolute;bottom:34px;left:0;right:0;font:700 24px Nunito;color:#fff;opacity:.75}'
      f'.pill{{display:inline-block;background:#fff;color:#1c1030;border-radius:99px;padding:18px 42px;font:900 40px Nunito}}</style></head><body>{body}'
      '<div class="ai">AI-generated art · Cat Lovers</div></body></html>')
def img(p, mh, extra=''): return f'<img src="file://{S}/{p}" style="max-height:{mh}px;max-width:100%;display:block;border-radius:14px;{extra}">'
END = lambda t, s: f'<div class="t">{e(t)}</div><div class="s">{s}</div><div class="pill">The link is in my bio</div>'
B = [('1-kitten-playtime', '#ff4f9a', 'Kitten Playtime', 'cat/store/item-catlovers1.jpg', 'Big, easy kitten pages for little hands 🖍️', ['cat/pages/104.png', 'cat/pages/112.png', 'cat/pages/125.png'], 40),
     ('2-cat-breed-mandalas', '#2a0d2e', 'Cat Breed Mandalas', 'cat/store/item-catlovers2.jpg', 'Your cat\'s breed… as a mandala ✨', ['cat/pages/201.png', 'cat/pages/209.png', 'cat/pages/217.png'], 40),
     ('3-stained-glass-cats', '#141a3a', 'Stained Glass Cats', 'daily/d01/up/store/item-catlovers3.jpg', 'Cats in stained glass, ready for your colors 🌙', ['daily/d01/pages/203.png', 'daily/d01/pages/211.png', 'daily/d01/pages/222.png'], 30)]
posts = [('0-intro', '#5a2a6e', ['<div class="t">New cat coloring books 🐱🎨</div><div class="s">For kids and for grown-ups</div><div style="display:flex;gap:18px;justify-content:center">'
          + ''.join(img(b[3], 420) for b in B) + '</div>']
          + [f'<div class="t">{e(b[2])}</div>' + img(b[3], 1180) for b in B]
          + [END('Print at home 🖨️', 'Instant PDF download<br>One design per page')])]
for name, bg, title, cover, hook, pages, n in B:
    sl = [f'<div class="t">{e(hook)}</div>' + img(cover, 1180)]
    for p in pages: sl.append(f'<div class="card">{img(p, 1300)}</div><div class="s">{e(title)} · {n} pages</div>')
    sl.append(END(title, f'{n} original designs<br>Instant PDF download · print at home'))
    posts.append((name, bg, sl))
posts.append(('4-posters', '#7b5cff', ['<div class="t">Cat posters for your wall 🐾</div>' + img('cat/posters/cat-lovers-poster-1.jpg', 1100, 'border:14px solid #fff'),
    img('cat/posters/cat-lovers-poster-2.jpg', 1300, 'border:14px solid #fff'), END('Cat Lovers posters', 'Instant download<br>Print at home in any size you like')]))
posts.append(('5-personalized', '#ff7eb6', ['<div class="t">Your cat on every page 🐱</div><div class="s">A coloring book made from your photos</div>' + '<img src="file:///home/user/georgialea-site/docs/creator-books/catlovers/personalized/sample-cover.jpg" style="max-height:1150px;max-width:100%;display:block;border-radius:14px">',
    '<div class="t">How it works</div><div class="s">1. Send a few photos of your cat<br><br>2. Add a name for the cover<br><br>3. Download your book as a PDF</div>',
    END('Personalized cat coloring book', 'Downloadable PDF only<br>Nothing printed or shipped')]))
for name, bg, sl in posts:
    d = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', name); os.makedirs(d, exist_ok=True)
    for i, body in enumerate(sl, 1): open(os.path.join(d, f'{i:02d}.html'), 'w').write(page(body, bg))
print(len(posts), 'posts')
