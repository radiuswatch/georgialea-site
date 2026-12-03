# Builds HTML for each Dog Lovers book: KDP interior, KDP full-wrap cover, store PDF, front cover image, KDP listing sheet.
# Then render-pdf.cjs turns the HTML into PDFs/JPGs.
#   python3 build.py   ->  out/<n>-<slug>/{interior,cover,digital,front}.html + listing.txt
import os, html
from books import BOOKS, PRICE, PEN, STORE
H = os.path.dirname(os.path.abspath(__file__))
PAGES = 86                          # 4 front pages + 40 designs with blank backs + thank-you + blank
SPINE = round(PAGES * 0.002252, 4)  # KDP white paper, inches
CW = 0.125 + 8.5 + SPINE + 8.5 + 0.125
FONTS = ('https://fonts.googleapis.com/css2?family=Fredoka:wght@500;700&family=Cinzel:wght@700;900&family=Playfair+Display:ital,wght@0,700;0,900;1,700'
         '&family=Baloo+2:wght@600;800&family=Bangers&family=Nunito:wght@400;600;800&display=block')
e = html.escape

def head(w, h, extra=''):
    return (f'<!doctype html><html><head><meta charset="utf-8"><link href="{FONTS}" rel="stylesheet"><style>'
            f'@page{{size:{w}in {h}in;margin:0}}*{{margin:0;padding:0;box-sizing:border-box}}html,body{{background:#fff}}'
            f'.pg{{width:{w}in;height:{h}in;position:relative;overflow:hidden;page-break-after:always;font-family:Nunito}}{extra}</style></head><body>')

def front_panel(b, w, h):
    """Front cover art with title block; w/h include bleed where used."""
    art = f'file://{H}/raw/{600 + b["n"]}.png'
    dark = b['n'] == 2
    sub_col = '#fff' if dark else b['ink']
    return (f'<div style="position:absolute;inset:0;background:{b["bg"]} url({art}) center bottom/cover no-repeat"></div>'
            f'<div style="position:absolute;left:0;right:0;top:0;height:{h*0.36:.2f}in;background:linear-gradient({b["bg"]} 70%,transparent)"></div>'
            f'<div style="position:absolute;left:.6in;right:.6in;top:.75in;text-align:center;color:{b["ink"]}">'
            f'<div style="font:{b["fw"]} {0.86 if len(b["title"])<14 else 0.66}in/1 \'{b["font"]}\';letter-spacing:.01em;'
            f'color:{b["accent"] if b["n"] in (1,4,5) else b["ink"]};{"-webkit-text-stroke:.03in #1b1b1b;" if b["n"]==5 else ""}'
            f'{"text-shadow:0 .04in 0 #173a6b;" if b["n"]==4 else ""}">{e(b["title"])}</div>'
            f'<div style="font:800 .25in/1.25 Nunito;margin-top:.14in;color:{sub_col}">{e(b["sub"])}</div>'
            f'<div style="display:inline-block;margin-top:.16in;padding:.07in .22in;border-radius:1in;background:{b["badge"]};color:#fff;font:800 .17in Nunito;letter-spacing:.04em">{e(b["tag"].upper())}</div></div>'
            f'<div style="position:absolute;right:.5in;bottom:.45in;color:#fff;font:800 .2in Nunito;letter-spacing:.12em;text-shadow:0 0 .08in rgba(0,0,0,.7)">DOG LOVERS</div>')

def interior(b):
    o = [head(8.5, 11, '.c{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:1in}'
                       '.art{position:absolute;left:.525in;top:.51in;width:7.45in;height:9.98in}')]
    o.append(f'<div class="pg"><div class="c"><div style="font:{b["fw"]} .8in/1.05 \'{b["font"]}\';color:#111">{e(b["title"])}</div>'
             f'<div style="font:600 .26in/1.35 Nunito;margin-top:.25in;color:#333">{e(b["long_sub"])}</div>'
             f'<div style="font:800 .2in Nunito;letter-spacing:.2em;margin-top:.8in">DOG LOVERS</div></div></div>')
    o.append(f'<div class="pg"><div class="c" style="justify-content:flex-end;padding-bottom:1.2in;font:400 .14in/1.6 Nunito;color:#333">'
             f'<p><b>{e(b["title"])}</b>: {e(b["long_sub"])}</p><p>Copyright © 2026 Dog Lovers. All rights reserved.</p>'
             f'<p>No part of this book may be copied or shared without written permission, except that the owner of this copy may photocopy pages for their own personal use.</p>'
             f'<p>The illustrations were created with the help of AI image tools, then selected and prepared for coloring by Dog Lovers.</p>'
             f'<p>More books: {e(STORE)}</p></div></div>')
    o.append('<div class="pg"><div class="c"><div style="font:800 .5in Nunito">This book belongs to</div>'
             '<div style="width:5.5in;border-bottom:.03in solid #111;margin-top:1.1in"></div>'
             '<div style="font:600 .2in Nunito;margin-top:1.4in;color:#444">Tip: slide a sheet of paper behind the page you are coloring.</div></div></div>')
    sw = ''.join('<div style="width:1.15in;height:.8in;border:.025in solid #111;border-radius:.12in"></div>' for _ in range(30))
    o.append(f'<div class="pg"><div class="c"><div style="font:800 .45in Nunito;margin-bottom:.4in">Test your colors</div>'
             f'<div style="display:grid;grid-template-columns:repeat(5,1.15in);gap:.25in">{sw}</div></div></div>')
    for k in range(1, 41):
        o.append(f'<div class="pg"><img class="art" src="file://{H}/pages/{b["n"]*100+k}.png"></div><div class="pg"></div>')
    others = ''.join(f'<li>{e(x["title"])}: {e(x["sub"])}</li>' for x in BOOKS if x is not b)
    o.append(f'<div class="pg"><div class="c"><div style="font:800 .55in Nunito">Thank you!</div>'
             f'<div style="font:600 .22in/1.5 Nunito;margin-top:.3in;max-width:6in">We hope you enjoyed coloring these pages. If you did, a short review on Amazon helps other dog lovers find this book.</div>'
             f'<div style="font:800 .24in Nunito;margin-top:.6in">More from Dog Lovers</div><ul style="font:600 .18in/1.7 Nunito;text-align:left;margin-top:.15in">{others}</ul></div></div>'
             '<div class="pg"></div>')
    return ''.join(o) + '</body></html>'

def digital(b):
    o = [head(8.5, 11, '.c{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:1in}'
                       '.art{position:absolute;left:.525in;top:.51in;width:7.45in;height:9.98in}')]
    o.append(f'<div class="pg">{front_panel(b, 8.5, 11)}</div>')
    o.append(f'<div class="pg"><div class="c" style="font:400 .15in/1.6 Nunito;color:#333"><div style="font:{b["fw"]} .6in/1.05 \'{b["font"]}\';color:#111;margin-bottom:.3in">{e(b["title"])}</div>'
             f'<p>{e(b["long_sub"])}</p><p style="margin-top:.3in"><b>How to use this file:</b> print any page on letter paper (8.5 x 11 in), at 100% or "fit to page". '
             f'Print as many copies as you like for yourself and your family.</p>'
             f'<p style="margin-top:.3in">Copyright © 2026 Dog Lovers. All rights reserved. For personal use only: please do not share or resell this file.</p>'
             f'<p>The illustrations were created with the help of AI image tools, then selected and prepared for coloring by Dog Lovers.</p>'
             f'<p style="margin-top:.3in">A printed paperback is coming soon to Amazon. Watch {e(STORE)} for the link.</p></div></div>')
    for k in range(1, 41):
        o.append(f'<div class="pg"><img class="art" src="file://{H}/pages/{b["n"]*100+k}.png"></div>')
    return ''.join(o) + '</body></html>'

def cover(b):
    thumbs = ''.join(f'<img src="file://{H}/pages/{b["n"]*100+k}.png" style="width:1.45in;height:1.94in;background:#fff;border:.03in solid #fff;border-radius:.06in;box-shadow:0 .03in .1in rgba(0,0,0,.25)">'
                     for k in (1, 7, 15, 22, 30, 38))
    dark = b['n'] == 2
    col = '#fff' if dark else b['ink']
    bul = ''.join(f'<li>{e(x)}</li>' for x in b['bullets'][:4])
    back = (f'<div style="position:absolute;left:0;top:0;width:{0.125+8.5}in;height:11.25in;background:{b["bg"]};color:{col}">'
            f'<div style="position:absolute;left:.75in;right:.65in;top:.8in">'
            f'<div style="font:{b["fw"]} .48in/1.05 \'{b["font"]}\';color:{b["accent"] if not dark else b["ink"]}">{e(b["title"])}</div>'
            f'<div style="font:400 .17in/1.55 Nunito;margin-top:.2in">{e(b["desc"])}</div>'
            f'<ul style="font:700 .16in/1.6 Nunito;margin:.18in 0 0 .25in">{bul}</ul>'
            f'<div style="display:grid;grid-template-columns:repeat(3,1.45in);gap:.25in;margin-top:.35in;justify-content:center">{thumbs}</div></div>'
            f'<div style="position:absolute;left:.75in;bottom:.7in;font:800 .17in Nunito;letter-spacing:.14em">DOG LOVERS</div></div>')
    spine = f'<div style="position:absolute;left:{0.125+8.5}in;top:0;width:{SPINE}in;height:11.25in;background:{b["accent"]}"></div>'
    front = (f'<div style="position:absolute;left:{0.125+8.5+SPINE}in;top:0;width:{8.5+0.125}in;height:11.25in;overflow:hidden">'
             f'{front_panel(b, 8.625, 11.25)}</div>')
    return head(round(CW, 4), 11.25) + f'<div class="pg">{back}{spine}{front}</div></body></html>'

def front(b):
    return head(8.5, 11) + f'<div class="pg">{front_panel(b, 8.5, 11)}</div></body></html>'

def listing(b):
    return '\n'.join([
        f'KDP PAPERBACK LISTING: {b["title"]}', '',
        'Language: English', f'Book title: {b["title"]}', f'Subtitle: {b["long_sub"].split(": ",1)[1] if ": " in b["long_sub"] else b["long_sub"]}',
        f'Series: Dog Lovers Coloring Books (book {b["n"]})', f'Author: {PEN}  (pen name; leave contributors empty)', '',
        'Description:', b['desc'], '', *[f'- {x}' for x in b['bullets']], '',
        'Publishing rights: I own the copyright and I hold the necessary publishing rights.',
        'Primary audience: sexually explicit images or title = No.' + ('  Reading age: 4 to 8.' if b['n'] == 4 else '  Reading age: leave empty (adults).'),
        f'Categories: 1) {b["cats"][0]}   2) {b["cats"][1]}',
        'Keywords (7 boxes):', *[f'  {i+1}. {k}' for i, k in enumerate(b['keywords'])], '',
        'AI-generated content: YES. Images: "Entire work, with extensive editing" or the closest option; tool: "OpenAI GPT Image (via Higgsfield)". Text: NO (written by us). Translations: NO.',
        '', 'PRINT OPTIONS', 'ISBN: get a free KDP ISBN.', 'Print options: Black & white interior, white paper.',
        'Trim size: 8.5 x 11 in.  Bleed: No bleed.  Paperback cover finish: Glossy.',
        f'Manuscript: interior.pdf ({PAGES} pages).  Cover: "Upload a cover you already have" -> cover.pdf (spine {SPINE} in, no spine text).',
        'Launch Previewer -> check, then Approve.', '',
        f'PRICING: Amazon.com list price {PRICE} (Amazon converts the other markets). Territories: all. Expanded Distribution: leave OFF.',
        'Click "Publish your paperback". Amazon review usually takes up to 72 hours.',
        'When it is live, send me the Amazon link and I will add a "Buy the printed book on Amazon" button in the Dog Lovers store.'])

for b in BOOKS:
    d = os.path.join(H, 'out', f'{b["n"]}-{b["slug"]}'); os.makedirs(d, exist_ok=True)
    for name, fn in (('interior', interior), ('cover', cover), ('digital', digital), ('front', front)):
        open(os.path.join(d, name + '.html'), 'w').write(fn(b))
    open(os.path.join(d, 'listing.txt'), 'w').write(listing(b))
print('spine', SPINE, 'cover width', round(CW, 4))
