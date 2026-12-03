# TikTok (1080x1920) + Instagram (1080x1350) slideshow ad for the 4 Dog Lovers posters -> out-ads/6-posters/
import os
from slides_lib import page, img, H
T = ['Backyard Pals', 'Golden Afternoon', 'Puppy Playdate', 'Meadow Friends']
P = lambda i: f'posters/dog-lovers-poster-{i}.jpg'
sl = ['<div class="t">Sunny puppy posters for your wall ☀️🐶</div><div style="display:grid;grid-template-columns:1fr 1fr;gap:16px;width:{G}px">'
      + ''.join(img(P(i), 2000).replace('max-height:2000px;', '') for i in range(1, 5)) + '</div>']
sl += [f'<div class="t">{t}</div>' + f'<div class="card" style="padding:16px">{img(P(i), "{BIG}")}</div>' for i, t in enumerate(T, 1)]
sl += ['<div class="t">Print at home 🖼️</div><div class="s">$3.69 each · instant download<br>Sharp up to about 14 x 14 in</div><div class="pill">The link is in my bio</div>']
d = os.path.join(H, 'out-ads', '6-posters'); os.makedirs(d, exist_ok=True)
for fmt, w, h in (('tt', 1080, 1920), ('ig', 1080, 1350)):
    for i, body in enumerate(sl, 1):
        body = body.replace('{BIG}', str(960 if h > 1500 else 900)).replace('{G}', str(900 if h > 1500 else 760))
        open(os.path.join(d, f'{fmt}-{i:02d}.html'), 'w').write(page(w, h, body, '#2f5d3a'))
print(len(sl))
