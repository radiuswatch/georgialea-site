# Daily dog + cat books and poster (see RUNBOOK.md). Work dir W = <scratchpad>/daily/dNN (raw/<index>.png from Higgsfield).
#   python3 make.py NN requests            -> JSON list of image requests (needs days/dNN.json with the 30 + 30 page subjects)
#   python3 make.py NN build W             -> pages, KDP files, store PDF, previews, poster PDF; W/up/{media,store}, W/up/ids.json
#   python3 make.py NN merge W creators.json creator-store.json  -> *.new (refuses to run twice)
# Indexes: 101-130 dog pages, 201-230 cat pages, 601 dog cover, 602 cat cover, 701 poster art (2k), 801 poster 4096 upscale.
import json, os, sys, html, secrets, subprocess
from PIL import Image, ImageDraw, ImageFont
from plan import DAYS, STYLES, RULES, COVER, PAGES_PER_BOOK as NP, PRICE, POSTER_PRICE
H = os.path.dirname(os.path.abspath(__file__)); e = html.escape
def flat(f):  # some pages come back as black lines on a transparent background: put them on white first
    im = Image.open(f)
    if im.mode in ('RGBA', 'LA', 'P'): im = im.convert('RGBA'); bg = Image.new('RGBA', im.size, 'white'); bg.alpha_composite(im); im = bg
    return im.convert('RGB')
NOPOSTER = os.environ.get('NOPOSTER') == '1'   # books only, no poster (extra runs such as 2026-12-07 "two more coloring books")
NN = int(sys.argv[1]); ACT = sys.argv[2]; D = DAYS[NN - 1]; assert D[0] == NN
PALETTE = {  # per style: background, ink (title), accent, badge, dark background?
 'kids': ('#fff1c9', '#5b2a86', '#ff6b35', '#2bb3a3', False), 'toddler': ('#e3f6ff', '#1d4e89', '#ff8fab', '#ffb703', False),
 'kawaii': ('#ffe4f2', '#7a2c6b', '#ff5fa2', '#8f6cff', False), 'comic': ('#fff36b', '#1a1a1a', '#e63946', '#1d70d6', False),
 'bold': ('#f6ead8', '#4a2c1a', '#d9653b', '#3f7d5a', False), 'detailed': ('#1f3b2f', '#f4e3b2', '#e9b949', '#a84a5c', True),
 'realistic': ('#2b2b33', '#f2efe9', '#c9a46b', '#56707f', True), 'stained': ('#141a3a', '#f6d77a', '#e0a93b', '#2f8f8a', True),
 'zentangle': ('#f4f4f4', '#151515', '#7b2cbf', '#ff7b00', False), 'folk': ('#fdf0e0', '#9b1d20', '#e3711a', '#1f6f78', False),
 'geometric': ('#0f2a3d', '#ffffff', '#36c5f0', '#ff4f79', True), 'doodle': ('#ffffff', '#222222', '#ff3d7f', '#00a6a6', False),
 'vintage': ('#f3e2c7', '#7a2e1d', '#c2522d', '#3b6e8f', False), 'pattern': ('#2a1838', '#f9d56e', '#f28e2b', '#4bb3a6', True),
 'egypt': ('#1b2a4a', '#e9c46a', '#d4a017', '#2a9d8f', True), 'japan': ('#f7ede2', '#9d0208', '#d62828', '#264653', False)}
BRAND = {'dog': ('doglovers', 'Dog Lovers', 'DOG LOVERS'), 'cat': ('catlovers', 'Cat Lovers', 'CAT LOVERS')}

def books():
    out = []
    for n, kind, b in ((1, 'dog', D[1]), (2, 'cat', D[2])):
        title, sub, style, theme, cover = b; S = STYLES[style]; bg, ink, acc, badge, dark = PALETTE[style]
        cid, pen, caps = BRAND[kind]; num = (5 if kind == 'dog' else 2) + NN
        out.append(dict(n=n, kind=kind, id=f'{cid}{num}', creator=cid, pen=pen, caps=caps, slug=title.lower().replace(' ', '-').replace("'", ''),
            title=title, sub=sub, long_sub=sub + f': {NP} Original Designs', style=style, theme=theme, cover=cover, aud=S['aud'], age=S['age'],
            font=S['font'], fw=S['fw'], bg=bg, ink=ink, accent=acc, badge=badge, dark=dark, store=f'https://appplanetusa.com/{cid}/store/',
            tag=f'{NP} original designs · {S["aud"]}'))
    return out
B = books()
EXTRA = os.environ.get('EXTRA')   # extra books (plan.EXTRAS): replaces the day's two books, no poster
if EXTRA:
    from plan import EXTRAS; NOPOSTER = True; B = []
    for n, (kind, bid, bk) in enumerate(EXTRAS[EXTRA], 1):
        D2 = list(D); D2[n] = bk; D = tuple(D2)
        b = [x for x in books() if x['n'] == n][0]; cid, pen, caps = BRAND[kind]
        b.update(id=bid, kind=kind, key=f'b{n}', creator=cid, pen=pen, caps=caps, store=f'https://appplanetusa.com/{cid}/store/'); B.append(b)
PK, PSUBJ, PSTYLE = D[3]; PCID = BRAND[PK][0]; PNUM = (NN + 1) // 2 if PK == 'dog' else NN // 2
PID = ('dlposter%d' % (4 + PNUM)) if PK == 'dog' else ('clposter%d' % (2 + PNUM))
PTITLE = PSUBJ[0].upper() + PSUBJ[1:]

def requests():
    subj = json.load(open(f'{H}/days/{EXTRA}.json' if EXTRA else f'{H}/days/d{NN:02d}.json'))
    page = {"model": "gpt_image_2_6", "aspect_ratio": "3:4", "quality": "medium", "resolution": "2k"}
    cov = dict(page, quality="high"); R = []
    for b in B:
        S = subj[b.get('key', b['kind'])]; assert len(S) == NP and len(set(S)) == NP
        pre = STYLES[b['style']]['pre'] + RULES
        R += [{"index": b['n'] * 100 + 1 + i, "params": dict(page, prompt=pre + s + '.')} for i, s in enumerate(S)]
        bgname = 'dark' if b['dark'] else 'light'
        R.append({"index": 600 + b['n'], "params": dict(cov, prompt=COVER.format(aud=b['aud'], title=b['title'], theme=b['theme'], cover=b['cover'], style=b['style'], bgname=bgname))})
    if not NOPOSTER: R.append({"index": 701, "params": {"model": "gpt_image_2_6", "aspect_ratio": "1:1", "quality": "high", "resolution": "2k",
              "prompt": f"Wall art poster: {PSUBJ}, {PSTYLE}. Beautiful, detailed, full color, gallery quality composition, no border. No text, no letters, no signature."}})
    return R

FONTS = ('https://fonts.googleapis.com/css2?family=Fredoka:wght@500;700&family=Cinzel:wght@700;900&family=Playfair+Display:ital,wght@0,700;0,900;1,700'
         '&family=Baloo+2:wght@600;800&family=Bangers&family=Nunito:wght@400;600;800&display=block')
PAGES = 4 + 2 * NP + 2; SPINE = round(PAGES * 0.002252, 4); CW = 0.125 + 8.5 + SPINE + 8.5 + 0.125
def head(w, h, extra=''):
    return (f'<!doctype html><html><head><meta charset="utf-8"><link href="{FONTS}" rel="stylesheet"><style>@page{{size:{w}in {h}in;margin:0}}'
            f'*{{margin:0;padding:0;box-sizing:border-box}}html,body{{background:#fff}}.pg{{width:{w}in;height:{h}in;position:relative;overflow:hidden;page-break-after:always;font-family:Nunito}}'
            '.c{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:1in}'
            f'.art{{position:absolute;left:.525in;top:.51in;width:7.45in;height:9.98in}}{extra}</style></head><body>')
def front_panel(W, b, h):
    art = f'file://{W}/raw/{600 + b["n"]}.png'; sub = '#fff' if b['dark'] else b['ink']
    size = 0.86 if len(b['title']) < 14 else (0.7 if len(b['title']) < 20 else 0.56)
    return (f'<div style="position:absolute;inset:0;background:{b["bg"]} url({art}) center bottom/cover no-repeat"></div>'
            f'<div style="position:absolute;left:0;right:0;top:0;height:{h*0.38:.2f}in;background:linear-gradient({b["bg"]} 70%,transparent)"></div>'
            f'<div style="position:absolute;left:.6in;right:.6in;top:.7in;text-align:center">'
            f'<div style="font:{b["fw"]} {size}in/1.02 \'{b["font"]}\';color:{b["ink"]}">{e(b["title"])}</div>'
            f'<div style="font:800 .24in/1.25 Nunito;margin-top:.14in;color:{sub}">{e(b["sub"])}</div>'
            f'<div style="display:inline-block;margin-top:.16in;padding:.07in .22in;border-radius:1in;background:{b["badge"]};color:#fff;font:800 .17in Nunito;letter-spacing:.04em">{e(b["tag"].upper())}</div></div>'
            f'<div style="position:absolute;right:.5in;bottom:.45in;color:#fff;font:800 .2in Nunito;letter-spacing:.12em;text-shadow:0 0 .08in rgba(0,0,0,.7)">{b["caps"]}</div>')
def pg(W, b, k): return f'file://{W}/pages/{b["n"] * 100 + k}.png'
def interior(W, b):
    o = [head(8.5, 11), f'<div class="pg"><div class="c"><div style="font:{b["fw"]} .8in/1.05 \'{b["font"]}\';color:#111">{e(b["title"])}</div>'
         f'<div style="font:600 .26in/1.35 Nunito;margin-top:.25in;color:#333">{e(b["long_sub"])}</div><div style="font:800 .2in Nunito;letter-spacing:.2em;margin-top:.8in">{b["caps"]}</div></div></div>',
         f'<div class="pg"><div class="c" style="justify-content:flex-end;padding-bottom:1.2in;font:400 .14in/1.6 Nunito;color:#333"><p><b>{e(b["title"])}</b>: {e(b["long_sub"])}</p>'
         f'<p>Copyright © 2026 {b["pen"]}. All rights reserved.</p><p>No part of this book may be copied or shared without written permission, except that the owner of this copy may photocopy pages for their own personal use.</p>'
         f'<p>The illustrations were created with the help of AI image tools, then selected and prepared for coloring by {b["pen"]}.</p><p>More books: {e(b["store"])}</p></div></div>',
         '<div class="pg"><div class="c"><div style="font:800 .5in Nunito">This book belongs to</div><div style="width:5.5in;border-bottom:.03in solid #111;margin-top:1.1in"></div>'
         '<div style="font:600 .2in Nunito;margin-top:1.4in;color:#444">Tip: slide a sheet of paper behind the page you are coloring.</div></div></div>',
         '<div class="pg"><div class="c"><div style="font:800 .45in Nunito;margin-bottom:.4in">Test your colors</div><div style="display:grid;grid-template-columns:repeat(5,1.15in);gap:.25in">'
         + ''.join('<div style="width:1.15in;height:.8in;border:.025in solid #111;border-radius:.12in"></div>' for _ in range(30)) + '</div></div></div>']
    o += [f'<div class="pg"><img class="art" src="{pg(W, b, k)}"></div><div class="pg"></div>' for k in range(1, NP + 1)]
    o.append(f'<div class="pg"><div class="c"><div style="font:800 .55in Nunito">Thank you!</div><div style="font:600 .22in/1.5 Nunito;margin-top:.3in;max-width:6in">'
             f'We hope you enjoyed coloring these pages. If you did, a short review on Amazon helps other {b["kind"]} lovers find this book.</div>'
             f'<div style="font:800 .24in Nunito;margin-top:.6in">More from {b["pen"]}: {e(b["store"])}</div></div></div><div class="pg"></div>')
    return ''.join(o) + '</body></html>'
def digital(W, b):
    o = [head(8.5, 11), f'<div class="pg">{front_panel(W, b, 11)}</div>',
         f'<div class="pg"><div class="c" style="font:400 .15in/1.6 Nunito;color:#333"><div style="font:{b["fw"]} .6in/1.05 \'{b["font"]}\';color:#111;margin-bottom:.3in">{e(b["title"])}</div>'
         f'<p>{e(b["long_sub"])}</p><p style="margin-top:.3in"><b>How to use this file:</b> print any page on letter paper (8.5 x 11 in), at 100% or "fit to page". Print as many copies as you like for yourself and your family.</p>'
         f'<p style="margin-top:.3in">Copyright © 2026 {b["pen"]}. All rights reserved. For personal use only: please do not share or resell this file.</p>'
         f'<p>The illustrations were created with the help of AI image tools, then selected and prepared for coloring by {b["pen"]}.</p></div></div>']
    o += [f'<div class="pg"><img class="art" src="{pg(W, b, k)}"></div>' for k in range(1, NP + 1)]
    return ''.join(o) + '</body></html>'
def cover(W, b):
    col = '#fff' if b['dark'] else b['ink']
    th = ''.join(f'<img src="{pg(W, b, k)}" style="width:1.45in;height:1.94in;background:#fff;border:.03in solid #fff;border-radius:.06in;box-shadow:0 .03in .1in rgba(0,0,0,.25)">' for k in (1, 6, 12, 18, 24, 29))
    desc = (f'{NP} original {e(b["style"])}-style designs: {e(b["theme"])}. One design per page with blank backs, so markers do not bleed through. '
            f'Made for {e(b["aud"])}' + (f' ages {e(b["age"])}' if b['age'] else '') + '.')
    back = (f'<div style="position:absolute;left:0;top:0;width:8.625in;height:11.25in;background:{b["bg"]};color:{col}"><div style="position:absolute;left:.75in;right:.65in;top:.8in">'
            f'<div style="font:{b["fw"]} .48in/1.05 \'{b["font"]}\';color:{b["ink"]}">{e(b["title"])}</div><div style="font:400 .18in/1.55 Nunito;margin-top:.2in">{desc}</div>'
            f'<div style="display:grid;grid-template-columns:repeat(3,1.45in);gap:.25in;margin-top:.45in;justify-content:center">{th}</div></div>'
            f'<div style="position:absolute;left:.75in;bottom:.7in;font:800 .17in Nunito;letter-spacing:.14em">{b["caps"]}</div></div>')
    spine = f'<div style="position:absolute;left:8.625in;top:0;width:{SPINE}in;height:11.25in;background:{b["accent"]}"></div>'
    front = f'<div style="position:absolute;left:{8.625 + SPINE}in;top:0;width:8.625in;height:11.25in;overflow:hidden">{front_panel(W, b, 11.25)}</div>'
    return head(round(CW, 4), 11.25) + f'<div class="pg">{back}{spine}{front}</div></body></html>'
def listing(b):
    kw = [f'{b["kind"]} coloring book', f'{b["title"].lower()} coloring book', f'{b["style"]} coloring book {"for kids" if b["aud"] == "kids" else "for adults"}',
          f'{b["kind"]} lover gifts', f'{b["kind"]} coloring pages', f'{b["aud"]} coloring book animals', f'cute {b["kind"]} activity book']
    cat1 = "Children's Books > Activities, Crafts & Games > Coloring Books" if b['aud'] == 'kids' else 'Crafts, Hobbies & Home > Coloring Books for Grown-Ups > Animals'
    cat2 = f"Children's Books > Animals > {'Dogs' if b['kind'] == 'dog' else 'Cats'}" if b['aud'] == 'kids' else 'Crafts, Hobbies & Home > Coloring Books for Grown-Ups > Fantasy & Science Fiction'
    return '\n'.join([f'KDP PAPERBACK LISTING: {b["title"]}', '', 'Language: English', f'Book title: {b["title"]}', f'Subtitle: {b["long_sub"]}',
        f'Series: {b["pen"]} Coloring Books', f'Author: {b["pen"]}  (pen name; leave contributors empty)', '', 'Description:',
        f'{NP} original {b["style"]}-style {b["kind"]} designs: {b["theme"]}. One design per page, blank backs so markers do not bleed. Large 8.5 x 11 in pages.', '',
        'Publishing rights: I own the copyright and I hold the necessary publishing rights.',
        'Primary audience: sexually explicit = No.' + (f'  Reading age: {b["age"]}.' if b['age'] else '  Reading age: leave empty.'),
        f'Categories: 1) {cat1}   2) {cat2}', 'Keywords (7 boxes):', *[f'  {i + 1}. {k}' for i, k in enumerate(kw)], '',
        'AI-generated content: YES. Images: "Entire work, with extensive editing"; tool: "OpenAI GPT Image (via Higgsfield)". Text: NO.', '',
        'PRINT: free KDP ISBN; black & white interior, white paper; 8.5 x 11 in; no bleed; glossy cover.',
        f'Manuscript: interior.pdf ({PAGES} pages). Cover: cover.pdf (spine {SPINE} in, no spine text).', f'PRICE: {PRICE}. Territories: all. Expanded Distribution: OFF.'])

def mark(im):
    im = im.convert('RGBA'); W_, H_ = im.size; F = '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'
    t = Image.new('RGBA', (W_ * 2, 300), (0, 0, 0, 0)); ImageDraw.Draw(t).text((W_, 150), 'PREVIEW', font=ImageFont.truetype(F, 170), fill=(200, 30, 30, 80), anchor='mm')
    t = t.rotate(52, expand=True); im.alpha_composite(t, ((W_ - t.width) // 2, (H_ - t.height) // 2)); return im.convert('RGB')

def build(W):
    for d in ('pages', 'out', 'up/media', 'up/store'): os.makedirs(f'{W}/{d}', exist_ok=True)
    for b in B:
        for k in range(1, NP + 1):
            i = b['n'] * 100 + k; im = flat(f'{W}/raw/{i}.png').convert('L').resize((2235, 2994), Image.LANCZOS)
            im.point(lambda v: 255 if v > 150 else 0).convert('1').save(f'{W}/pages/{i}.png', dpi=(300, 300), optimize=True)
        od = f'{W}/out/{b["n"]}-{b["slug"]}'; os.makedirs(od, exist_ok=True)
        for name, fn in (('interior', interior), ('digital', digital), ('cover', cover)): open(f'{od}/{name}.html', 'w').write(fn(W, b))
        open(f'{od}/front.html', 'w').write(head(8.5, 11) + f'<div class="pg">{front_panel(W, b, 11)}</div></body></html>')
        open(f'{od}/listing.txt', 'w').write(listing(b))
    subprocess.run(['node', f'{H}/render.cjs', f'{W}/out'], check=True)
    ids = json.load(open(f'{W}/up/ids.json')) if os.path.exists(f'{W}/up/ids.json') else {}
    for b in B:
        od = f'{W}/out/{b["n"]}-{b["slug"]}'; mid = ids.setdefault(b['id'], secrets.token_hex(5))
        subprocess.run(['cp', f'{od}/digital.pdf', f'{W}/up/media/{mid}.pdf'], check=True)
        f = Image.open(f'{od}/front-hi.png').convert('RGB'); f = f.resize((900, int(900 * f.height / f.width)), Image.LANCZOS)
        f.save(f'{W}/up/store/item-{b["id"]}.jpg', quality=86); mark(f).save(f'{W}/up/store/prev-{b["id"]}-1.jpg', quality=84)
        for k, p in enumerate((1, 8, 15, 22), 2):
            pgi = Image.open(f'{W}/pages/{b["n"] * 100 + p}.png').convert('L').resize((745, 998), Image.LANCZOS)
            c = Image.new('RGB', (850, 1100), 'white'); c.paste(pgi, (52, 51)); mark(c.resize((900, 1165), Image.LANCZOS)).save(f'{W}/up/store/prev-{b["id"]}-{k}.jpg', quality=82)
    if NOPOSTER: json.dump(ids, open(f'{W}/up/ids.json', 'w'), indent=1); print('built (no poster)', ids); return
    big = Image.open(f'{W}/raw/801.png').convert('RGB')
    if big.size != (4096, 4096): big = big.resize((4096, 4096), Image.LANCZOS)
    pgp = Image.new('RGB', (2550, 3300), 'white'); d = ImageDraw.Draw(pgp); BF = '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'; RF = BF.replace('-Bold', '-Regular')
    d.text((1275, 210), PTITLE[:48], font=ImageFont.truetype(BF, 80), fill='#1b1b1b', anchor='mm'); pgp.paste(big.resize((2250, 2250), Image.LANCZOS), (150, 360))
    d.text((1275, 2830), 'Letter size (8.5 x 11 in). Print at 100% on photo or heavy paper.', font=ImageFont.truetype(RF, 50), fill='#333', anchor='mm')
    d.text((1275, 2910), 'Page 1 is the full 4096 x 4096 poster: sharp up to about 14 x 14 in.', font=ImageFont.truetype(RF, 50), fill='#333', anchor='mm')
    d.text((1275, 3060), f'{BRAND[PK][1]} · AI-generated art · personal use only', font=ImageFont.truetype(RF, 38), fill='#777', anchor='mm')
    pmid = ids.setdefault(PID, secrets.token_hex(5))
    big.save(f'{W}/up/media/{pmid}.pdf', 'PDF', resolution=300, save_all=True, append_images=[pgp], quality=90, title=BRAND[PK][1] + ' poster', author=BRAND[PK][1])
    sm = big.resize((900, 900), Image.LANCZOS); sm.save(f'{W}/up/store/item-{PID}.jpg', quality=86); mark(sm).save(f'{W}/up/store/prev-{PID}-1.jpg', quality=84)
    mark(pgp.resize((900, 1165), Image.LANCZOS)).save(f'{W}/up/store/prev-{PID}-2.jpg', quality=84)
    json.dump(ids, open(f'{W}/up/ids.json', 'w'), indent=1); print('built', ids)

def merge(W, cf, sf):
    ids = json.load(open(f'{W}/up/ids.json')); C = json.load(open(cf)); S = json.load(open(sf)); now = f'2026-12-{2 + NN:02d}T08:00:00+00:00' if NN <= 29 else '2027-01-01T08:00:00+00:00'   # day 1 = Dec 3, 2026
    rel = os.environ.get('REL') or now[:10]; no = max(v.get('no', 0) for v in C['media'].values())
    def med(mid, cid, name, tags):
        nonlocal no; no += 1; assert mid not in C['media']
        C['media'][mid] = {'id': mid, 'creator': cid, 'name': name, 'stored': mid + '.pdf', 'kind': 'pdf', 'tags': tags, 'size': os.path.getsize(f'{W}/up/media/{mid}.pdf'), 'added': now, 'no': no}
    for b in B:
        i = b['id']; assert i not in S['items']; med(ids[i], b['creator'], f'{b["creator"]}-{b["slug"]}.pdf', ('book, store, coloring, extra ' + EXTRA) if EXTRA else 'book, store, coloring, daily run day %d' % NN)
        S['items'][i] = {'id': i, 'creator': b['creator'], 'type': 'pdf', 'name': b['title'], 'sub': b['sub'], 'price': PRICE, 'file': ids[i], 'url': '', 'btn': '', 'amazon': '',
            'bullets': [f'{NP} original designs, one per page', f'{b["style"].capitalize()} style: {b["theme"]}', 'For ' + b['aud'] + (f' ages {b["age"]}' if b['age'] else ''),
                        'Print at home on letter paper', f'{NP + 2}-page PDF, instant download'],
            'released': rel, 'on': True, 'order': 20 + NN, 'cover': f'item-{i}.jpg', 'cats': ['coloring', 'creative'], 'preview': [f'prev-{i}-{n}.jpg' for n in range(1, 6)]}
    if NOPOSTER: json.dump(C, open(cf + '.new', 'w'), ensure_ascii=False, indent=4); json.dump(S, open(sf + '.new', 'w'), ensure_ascii=False, indent=4); print('merged (no poster) day', NN, [b['id'] for b in B]); return
    assert PID not in S['items']; med(ids[PID], PCID, f'{PCID}-poster-{PID}.pdf', 'poster, store, daily run day %d' % NN)
    S['items'][PID] = {'id': PID, 'creator': PCID, 'type': 'pdf', 'name': 'Poster: ' + PTITLE[:40], 'sub': PSTYLE[0].upper() + PSTYLE[1:], 'price': POSTER_PRICE, 'file': ids[PID],
        'url': '', 'btn': '', 'amazon': '', 'bullets': ['Sharp 4096 x 4096 art, up to about 14 x 14 in', 'Plus a ready-to-print letter-size page', 'Print at home or at any photo shop', 'Instant PDF download'],
        'released': rel, 'on': True, 'order': 40 + NN, 'cover': f'item-{PID}.jpg', 'cats': ['posters'], 'preview': [f'prev-{PID}-1.jpg', f'prev-{PID}-2.jpg']}
    json.dump(C, open(cf + '.new', 'w'), ensure_ascii=False, indent=4); json.dump(S, open(sf + '.new', 'w'), ensure_ascii=False, indent=4); print('merged day', NN, [b['id'] for b in B], PID)

if ACT == 'requests': print(json.dumps(requests()))
elif ACT == 'build': build(os.path.abspath(sys.argv[3]))
elif ACT == 'merge': merge(os.path.abspath(sys.argv[3]), sys.argv[4], sys.argv[5])
elif ACT == 'info': print(json.dumps({'books': [{k: b[k] for k in ('id', 'title', 'style', 'theme', 'aud')} for b in B], 'poster': [PID, PSUBJ, PSTYLE]}, indent=1))
