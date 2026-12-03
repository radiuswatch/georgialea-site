#!/usr/bin/env python3
"""Personalized Dog Lovers cover (Joseph 2026-12-03: "design the covers so they don't cover the dogs up").
The buyer's photo and the book's dog art sit side by side as two cards (nothing overlaps the dogs), with three of the
book's coloring pages below. Writes an HTML page (8.5x11 in at 96 px/in); render-cover.cjs turns it into PNG/PDF.
Usage: cover.py --book 4 --name Sophia --banner "Happy 6th Birthday!" --from "Love, Grandma" --photo photo.jpg \
       --raw <folder with 401.png...> --font LilitaOne-Regular.ttf --out cover.html [--pages 403,417,429]"""
import argparse, html, json, pathlib
BOOKS = {  # bg, title, ribbon, subtitle, line color for the page cards
  1: ('#f6ead6', '#c8613a', '#7c9a6b', '#5a3522', 'Cozy Paws'),
  2: ('#0b0f2e', '#f3d27a', '#8a2c6d', '#f6efe9', 'Dog Breed Mandalas'),
  3: ('#f7ecd6', '#5b3a12', '#5f7d4a', '#5b3a12', 'Golden Hearts'),
  4: ('#bfe6ff', '#ff6b4a', '#1f8bd1', '#1f5f8b', 'Puppy Playtime'),
  5: ('#ffd60a', '#e63946', '#118ab2', '#1b1b1b', 'Dogs Doing Human Things')}
CATS = {  # Cat Lovers books (2026-12-03): --pet cat --book N uses catloversN, art from --art, pages from --pagefiles
  1: ('#ffd9ec', '#ff4f9a', '#7b5cff', '#5a2a6e', 'Kitten Playtime'),
  2: ('#2a0d2e', '#f3c96b', '#b03a7a', '#f6efe9', 'Cat Breed Mandalas'),
  3: ('#141a3a', '#f3d27a', '#2f8f83', '#f6efe9', 'Stained Glass Cats')}
OCC = {'birthday': 'Happy Birthday!', 'holiday': 'Happy Holidays!', 'school': 'Our Class Coloring Book', 'other': 'Made Just for You'}
def main():
    a = argparse.ArgumentParser(); a.add_argument('--book', type=int, required=True); a.add_argument('--name', required=True)
    a.add_argument('--banner', default=''); a.add_argument('--occasion', default='birthday'); a.add_argument('--from', dest='frm', default='')
    a.add_argument('--photo', required=True); a.add_argument('--raw', required=True); a.add_argument('--font', required=True)
    a.add_argument('--pages', default=''); a.add_argument('--pet', default='dog'); a.add_argument('--art', default=''); a.add_argument('--pagefiles', default=''); a.add_argument('--palette', default=''); a.add_argument('--out', required=True); o = a.parse_args()
    bg, tc, rc, sc = (o.palette.split(',') if o.palette else (CATS if o.pet == 'cat' else BOOKS)[o.book][:4]); raw = pathlib.Path(o.raw).resolve(); u = lambda p: pathlib.Path(p).resolve().as_uri()
    pages = [int(x) for x in o.pages.split(',')] if o.pages else [o.book * 100 + n for n in (3, 17, 29)]
    import re; name = o.name.strip()
    poss = name if re.search(r"['\u2019]s\b|['\u2019]$", name) else name + ('\u2019' if name.lower().endswith('s') else '\u2019s')   # "Ms. Lopez's Class" stays as typed
    bones = ('<svg xmlns="http://www.w3.org/2000/svg" width="200" height="200"><g fill="%s" opacity=".10">'
      '<g transform="translate(50 50) rotate(-30)"><rect x="-22" y="-5" width="44" height="10" rx="5"/><circle cx="-22" cy="-6" r="7"/><circle cx="-22" cy="6" r="7"/><circle cx="22" cy="-6" r="7"/><circle cx="22" cy="6" r="7"/></g>'
      '<g transform="translate(150 140) rotate(25) scale(.75)"><rect x="-22" y="-5" width="44" height="10" rx="5"/><circle cx="-22" cy="-6" r="7"/><circle cx="-22" cy="6" r="7"/><circle cx="22" cy="-6" r="7"/><circle cx="22" cy="6" r="7"/></g></g></svg>') % tc
    if o.pet == 'cat':   # paw prints instead of bones
        bones = ('<svg xmlns="http://www.w3.org/2000/svg" width="200" height="200"><g fill="%s" opacity=".12">'
          '<g transform="translate(50 50) rotate(-20)"><ellipse cx="0" cy="9" rx="15" ry="12"/><ellipse cx="-17" cy="-9" rx="6" ry="7.5"/><ellipse cx="-6" cy="-18" rx="6" ry="7.5"/><ellipse cx="6" cy="-18" rx="6" ry="7.5"/><ellipse cx="17" cy="-9" rx="6" ry="7.5"/></g>'
          '<g transform="translate(150 140) rotate(25) scale(.75)"><ellipse cx="0" cy="9" rx="15" ry="12"/><ellipse cx="-17" cy="-9" rx="6" ry="7.5"/><ellipse cx="-6" cy="-18" rx="6" ry="7.5"/><ellipse cx="6" cy="-18" rx="6" ry="7.5"/><ellipse cx="17" cy="-9" rx="6" ry="7.5"/></g></g></svg>') % tc
    import urllib.parse
    bg_img = "url('data:image/svg+xml," + urllib.parse.quote(bones) + "')"
    pf = o.pagefiles.split(',') if o.pagefiles else [str(raw / f"{p}.png") for p in pages]
    cards = ''.join(f'<div class="pg" style="left:{x}px;transform:rotate({r}deg)"><img src="{u(p)}"></div>' for p, x, r in zip(pf, (78, 323, 568), (-4, 2, -3)))
    art = o.art or str(raw / f"{600 + o.book}.png"); pet = o.pet.capitalize(); brand = 'CAT LOVERS' if o.pet == 'cat' else 'DOG LOVERS'
    lum = lambda c: sum(int(c[i:i + 2], 16) * w for i, w in ((1, .3), (3, .59), (5, .11)))
    doc = f'''<!doctype html><html><head><meta charset="utf-8"><link href="https://fonts.googleapis.com/css2?family=Nunito:wght@800;900&display=block" rel="stylesheet"><style>
@font-face{{font-family:Lilita;src:url({u(o.font)})}}*{{margin:0;padding:0;box-sizing:border-box}}html,body{{width:816px;height:1056px;overflow:hidden}}
body{{position:relative;background:{bg_img} 0 0/200px 200px,{bg}}}
.t{{position:absolute;left:36px;right:36px;top:34px;text-align:center}}
.rib{{display:inline-block;max-width:700px;padding:10px 30px;border-radius:99px;background:{rc};color:#fff;font:32px Lilita;letter-spacing:.02em;box-shadow:0 0 0 5px #fff,0 0 30px 6px #ffd34ab0;white-space:nowrap}}
.nm{{font:128px/1.02 Lilita;color:{tc};margin-top:18px;-webkit-text-stroke:6px #fff;paint-order:stroke fill;white-space:nowrap}}
.sb{{font:40px/1.1 Lilita;color:{sc};margin-top:4px}}
.cd{{position:absolute;top:330px;border:12px solid #fff;border-radius:22px;background:#fff center/cover;box-shadow:0 16px 34px #0004}}
.ph{{left:34px;width:372px;height:372px;transform:rotate(-4deg)}}
.ar{{left:420px;top:352px;width:364px;height:322px;transform:rotate(3deg)}}
.pg{{position:absolute;top:742px;width:170px;height:220px;background:#fff;border-radius:8px;padding:8px;box-shadow:0 10px 22px #0004}}.pg img{{width:100%;height:100%;object-fit:contain}}
.fr{{position:absolute;left:50%;bottom:30px;transform:translateX(-50%);padding:8px 26px;border-radius:99px;background:#fffffff2;font:900 24px Nunito;color:{sc if lum(bg) > 110 else bg};white-space:nowrap}}
.br{{position:absolute;right:28px;bottom:36px;font:900 15px Nunito;letter-spacing:.14em;color:{tc}}}
</style></head><body>
<div class="t"><span class="rib">{html.escape(o.banner or OCC.get(o.occasion, OCC['other']))}</span><div class="nm" id="nm">{html.escape(poss)}</div><div class="sb">{pet} Coloring Book</div></div>
<div class="cd ph" style="background-image:url('{u(o.photo)}')"></div><div class="cd ar" style="background-image:url('{u(art)}')"></div>
{cards}{f'<div class="fr">{html.escape(o.frm)}</div>' if o.frm else ''}<div class="br">{brand}</div>
<script>var n=document.getElementById("nm"),s=128;while(n.scrollWidth>n.clientWidth&&s>40){{s-=4;n.style.fontSize=s+"px";}}</script></body></html>'''
    pathlib.Path(o.out).write_text(doc)
main()
