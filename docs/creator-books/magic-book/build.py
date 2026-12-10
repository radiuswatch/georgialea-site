# Emma & Bailey: The Magic Book (Volume 1): companion coloring book for the animated series (Joseph, 2026-12-04:
# "we have to create that Magic coloring book so they can follow along", "we need it in the store ... before the series starts").
#   python3 build.py -> out/{interior,cover,digital,front}.html + listing.txt ; then node render.cjs
import os, html
H = os.path.dirname(os.path.abspath(__file__)); e = html.escape
TITLE = 'Emma & Bailey: The Magic Book'; SUB = 'Coloring Book · Volume 1'
LONG_SUB = 'Coloring Book for Kids Ages 3-8, Volume 1: Color Along with the Show! 12 Magic Pages and 12 Story Scenes'
STORE = 'www.doglovers.space'; PRICE = '$9.99'
MAGIC = ['The little door and the winding path', 'The rope bridge', 'The stepping stones', 'The log tunnel', 'The owl tree',
         'The butterfly meadow', 'The rowboat', 'The moonlit steps', 'The rainbow waterfall', 'The garden gate', 'The berry patch', 'Home!']
SCENES = ['Picking berries', 'The storm is coming!', 'Run to the cabin!', 'What is glowing?', 'The Magic Book', 'Page one',
          'The glowing path', 'The broken bridge', 'Color Bailey!', 'Color Emma!', 'Under the stars', 'Grab your crayons!']
PAGES_KDP = 4 + 2 * 24 + 2 + 2   # front matter, designs with blank backs, how-to + thank-you spreads
SPINE = round(PAGES_KDP * 0.002252, 4); CW = 0.125 + 8.5 + SPINE + 8.5 + 0.125
FONTS = 'https://fonts.googleapis.com/css2?family=Baloo+2:wght@600;800&family=Nunito:wght@400;600;800&display=block'
DESC = ("Emma and her puppy Bailey are lost in Berry Woods. Their only way home is The Magic Book: every page Emma colors "
        "turns into a real path. Now kids can color the very same pages! This companion coloring book goes with the animated "
        "series Emma & Bailey: watch an episode, find the Magic Page Emma colors, and color it with her. Volume 1 has all 12 "
        "Magic Pages of the journey home plus 12 story scenes with Emma and Bailey.")
BULLETS = ['12 numbered Magic Pages: color the same page Emma colors in each episode', '12 story scenes with Emma and Bailey',
           'Big, simple lines for ages 3 to 8', 'One picture per page, blank backs so markers do not bleed', 'Large 8.5 x 11 in pages']

def head(w, h, extra=''):
    return (f'<!doctype html><html><head><meta charset="utf-8"><link href="{FONTS}" rel="stylesheet"><style>'
            f'@page{{size:{w}in {h}in;margin:0}}*{{margin:0;padding:0;box-sizing:border-box}}html,body{{background:#fff}}'
            f'.pg{{width:{w}in;height:{h}in;position:relative;overflow:hidden;page-break-after:always;font-family:Nunito}}'
            '.c{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:1in}'
            '.art{position:absolute;left:.525in;top:.7in;width:7.45in;height:9.98in;object-fit:contain;height:9.8in}'
            ".lab{position:absolute;left:0;right:0;top:.22in;text-align:center;font:800 .2in 'Baloo 2';color:#222}"
            f'{extra}</style></head><body>')

def front_panel(w, h):
    art = f'file://{H}/raw/301.png'
    return (f'<div style="position:absolute;inset:0;background:#a6e3b8 url({art}) center bottom/cover no-repeat"></div>'
            f'<div style="position:absolute;left:0;right:0;top:0;height:{h*0.46:.2f}in;background:linear-gradient(#1f6b3a 0%,#2e8a4c 66%,rgba(46,138,76,0))"></div>'
            f'<div style="position:absolute;left:.4in;right:.4in;top:.55in;text-align:center;color:#fff">'
            "<div style=\"font:800 .5in/1 'Baloo 2';letter-spacing:.02em;text-shadow:0 .03in 0 #0b3d1f\">Emma &amp; Bailey</div>"
            "<div style=\"font:800 1.02in/1 'Baloo 2';color:#ffd84a;-webkit-text-stroke:.025in #7a5200;paint-order:stroke fill;text-shadow:0 .06in .12in rgba(0,0,0,.35);margin-top:.04in\">The Magic Book</div>"
            '<div style="display:inline-block;margin-top:.14in;padding:.07in .24in;border-radius:1in;background:#fff;color:#1f6b3a;font:800 .19in Nunito;letter-spacing:.06em">COLORING BOOK · VOLUME 1</div>'
            '<div style="font:800 .24in Nunito;margin-top:.12in;text-shadow:0 .02in .06in rgba(0,0,0,.5)">Color along with the show!</div></div>'
            '<div style="position:absolute;right:.45in;bottom:.4in;color:#fff;font:800 .2in Nunito;letter-spacing:.12em;text-shadow:0 0 .08in rgba(0,0,0,.8)">DOG LOVERS</div>')

def design_pages(blank_backs):
    o = []
    for k, t in enumerate(MAGIC, 1):
        o.append(f'<div class="pg"><div class="lab">Magic Page {k} · {e(t)}</div><img class="art" src="file://{H}/pages/{100+k}.png"></div>' + ('<div class="pg"></div>' if blank_backs else ''))
    for k, t in enumerate(SCENES, 1):
        o.append(f'<div class="pg"><div class="lab">{e(t)}</div><img class="art" src="file://{H}/pages/{200+k}.png"></div>' + ('<div class="pg"></div>' if blank_backs else ''))
    return o

HOWTO = ('<div class="pg"><div class="c"><div style="font:800 .5in \'Baloo 2\'">How to color along</div>'
         '<ol style="font:600 .24in/1.6 Nunito;text-align:left;margin-top:.35in;max-width:6.2in">'
         '<li>Watch an episode of <b>Emma &amp; Bailey</b> on YouTube (<b>Emma and Bailey</b>, @Coloryourdog).</li>'
         '<li>When Emma says the page number, find that <b>Magic Page</b> in this book.</li>'
         '<li>Grab your crayons and color it with her!</li>'
         '<li>The story pages are yours to color any time.</li></ol>'
         '<div style="font:600 .2in Nunito;margin-top:.5in;color:#444">Tip: slide a sheet of paper behind the page you are coloring.</div></div></div>')
INFO = (f'<p><b>{e(TITLE)}</b>: {e(LONG_SUB)}</p><p>Copyright © 2026 Dog Lovers. All rights reserved.</p>'
        '<p>The illustrations were created with the help of AI image tools, then selected and prepared for coloring by Dog Lovers.</p>')

def interior():
    o = [head(8.5, 11)]
    o.append(f"<div class=\"pg\"><div class=\"c\"><div style=\"font:800 .5in 'Baloo 2'\">Emma &amp; Bailey</div><div style=\"font:800 .9in/1 'Baloo 2'\">The Magic Book</div>"
             f'<div style="font:600 .26in/1.35 Nunito;margin-top:.25in;color:#333">Coloring Book · Volume 1<br>Color along with the show!</div>'
             '<div style="font:800 .2in Nunito;letter-spacing:.2em;margin-top:.8in">DOG LOVERS</div></div></div>')
    o.append(f'<div class="pg"><div class="c" style="justify-content:flex-end;padding-bottom:1.2in;font:400 .14in/1.6 Nunito;color:#333">{INFO}'
             '<p>No part of this book may be copied or shared without written permission, except that the owner of this copy may photocopy pages for their own personal use.</p>'
             f'<p>More books: {e(STORE)}</p></div></div>')
    o.append('<div class="pg"><div class="c"><div style="font:800 .5in Nunito">This book belongs to</div>'
             '<div style="width:5.5in;border-bottom:.03in solid #111;margin-top:1.1in"></div></div></div>')
    o.append(HOWTO)
    o += design_pages(True)
    o.append('<div class="pg"><div class="c"><div style="font:800 .55in Nunito">Thank you!</div>'
             '<div style="font:600 .22in/1.5 Nunito;margin-top:.3in;max-width:6in">Emma and Bailey made it home, and you colored every page of the way. '
             'Look for Volume 2 for their next adventure! If you enjoyed this book, a short review on Amazon helps other families find it.</div>'
             f'<div style="font:800 .22in Nunito;margin-top:.5in">More coloring books: {e(STORE)}</div></div></div><div class="pg"></div>')
    o.append('<div class="pg"></div><div class="pg"></div>')
    return ''.join(o) + '</body></html>'

def digital():
    o = [head(8.5, 11), f'<div class="pg">{front_panel(8.5, 11)}</div>']
    o.append('<div class="pg"><div class="c" style="font:400 .15in/1.6 Nunito;color:#333">'
             f"<div style=\"font:800 .55in/1.05 'Baloo 2';color:#1f6b3a;margin-bottom:.3in\">The Magic Book</div>{INFO}"
             '<p style="margin-top:.3in"><b>How to use this file:</b> print any page on letter paper (8.5 x 11 in), at 100% or "fit to page". '
             'Print as many copies as you like for yourself and your family.</p>'
             '<p style="margin-top:.3in">For personal use only: please do not share or resell this file.</p></div></div>')
    o.append(HOWTO); o += design_pages(False)
    return ''.join(o) + '</body></html>'

def cover():
    thumbs = ''.join(f'<img src="file://{H}/pages/{k}.png" style="width:1.45in;height:1.94in;background:#fff;border:.03in solid #fff;border-radius:.06in;box-shadow:0 .03in .1in rgba(0,0,0,.25)">' for k in (101, 102, 201, 205, 209, 112))
    bul = ''.join(f'<li>{e(x)}</li>' for x in BULLETS[:4])
    back = (f'<div style="position:absolute;left:0;top:0;width:8.625in;height:11.25in;background:#1f6b3a;color:#fff">'
            '<div style="position:absolute;left:.75in;right:.65in;top:.8in">'
            "<div style=\"font:800 .5in/1.05 'Baloo 2';color:#ffd84a\">The Magic Book</div>"
            f'<div style="font:400 .17in/1.55 Nunito;margin-top:.2in">{e(DESC)}</div><ul style="font:700 .16in/1.6 Nunito;margin:.18in 0 0 .25in">{bul}</ul>'
            f'<div style="display:grid;grid-template-columns:repeat(3,1.45in);gap:.25in;margin-top:.35in;justify-content:center">{thumbs}</div></div>'
            '<div style="position:absolute;left:.75in;bottom:.7in;font:800 .17in Nunito;letter-spacing:.14em">DOG LOVERS</div></div>')
    spine = f'<div style="position:absolute;left:8.625in;top:0;width:{SPINE}in;height:11.25in;background:#ffd84a"></div>'
    front = f'<div style="position:absolute;left:{8.625+SPINE}in;top:0;width:8.625in;height:11.25in;overflow:hidden">{front_panel(8.625, 11.25)}</div>'
    return head(round(CW, 4), 11.25) + f'<div class="pg">{back}{spine}{front}</div></body></html>'

def listing():
    return '\n'.join([f'KDP PAPERBACK LISTING: {TITLE}', '', 'Language: English', 'Book title: Emma & Bailey: The Magic Book',
        'Subtitle: ' + LONG_SUB.split(', ', 1)[0] + ': Color Along with the Show! 12 Magic Pages and 12 Story Scenes',
        'Series: Emma & Bailey (book 1)', 'Author: Dog Lovers  (pen name; leave contributors empty)', '', 'Description:', DESC, '',
        *[f'- {x}' for x in BULLETS], '', 'Publishing rights: I own the copyright and I hold the necessary publishing rights.',
        'Primary audience: sexually explicit images or title = No.  Reading age: 3 to 8.',
        "Categories: 1) Juvenile Nonfiction > Activity Books > Coloring   2) Juvenile Fiction > Animals > Dogs",
        'Keywords (7 boxes):', '  1. coloring book for kids ages 4-8', '  2. dog coloring book for kids', '  3. magic coloring book',
        "  4. kids cartoon coloring book", '  5. coloring book for girls', '  6. puppy coloring book toddlers', '  7. Emma and Bailey', '',
        'AI-generated content: YES. Images: "Entire work, with extensive editing" or the closest option; tool: "OpenAI GPT Image and Google Nano Banana (via Higgsfield)". Text: NO. Translations: NO.',
        '', 'PRINT OPTIONS', 'ISBN: get a free KDP ISBN.', 'Print options: Black & white interior, white paper.', 'Trim size: 8.5 x 11 in.  Bleed: No bleed.  Cover finish: Glossy.',
        f'Manuscript: interior.pdf ({PAGES_KDP} pages).  Cover: "Upload a cover you already have" -> cover.pdf (spine {SPINE} in, no spine text).', '',
        f'PRICING: Amazon.com list price {PRICE}. Territories: all. Expanded Distribution: OFF.',
        'When it is live, send me the Amazon link and I will add the "Order the printed book on Amazon" button in the Dog Lovers store.'])

os.makedirs(os.path.join(H, 'out'), exist_ok=True)
for name, fn in (('interior', interior), ('cover', cover), ('digital', digital)):
    open(os.path.join(H, 'out', name + '.html'), 'w').write(fn())
open(os.path.join(H, 'out', 'front.html'), 'w').write(head(8.5, 11) + f'<div class="pg">{front_panel(8.5, 11)}</div></body></html>')
open(os.path.join(H, 'out', 'listing.txt'), 'w').write(listing())
print('kdp pages', PAGES_KDP, 'spine', SPINE)
