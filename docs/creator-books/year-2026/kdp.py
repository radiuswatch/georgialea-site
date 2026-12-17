# KDP paperback for "Emma & Bailey's Amazing 2026" (built the same day as the book; rule: KDP files for every new book).
#   pdfimages -png out/digital.pdf out/pg/p   (store PDF: p-000 color cover, p-001 title, p-002 belongs-to, p-003..p-032 pages 1-30, p-033 memory page)
#   python3 kdp.py -> out/kdp/{interior,cover}.html + listing.txt ; node kdp-render.cjs -> interior.pdf, cover.pdf
import os, html
H = os.path.dirname(os.path.abspath(__file__)); e = html.escape
PG = f'{H}/out/pg'; OUT = f'{H}/out/kdp'; os.makedirs(OUT, exist_ok=True)
FONTS = 'https://fonts.googleapis.com/css2?family=Nunito:wght@400;600;700;800&family=Baloo+2:wght@800&display=block'
STORE = 'www.doglovers.space'
PAGES = 4 + 2 * 30 + 2 + 2      # title, copyright, belongs-to, blank; 30 pages with blank backs; memory page + blank; thank-you + blank
SPINE = round(PAGES * 0.002252, 4); CW = round(0.125 + 8.5 + SPINE + 8.5 + 0.125, 4)
DESC = ('What a year! Color the biggest moments of 2026 with Emma and her puppy Bailey: astronauts flying around the Moon, '
        'a total solar eclipse, a robot running a half marathon, the Winter Games in Italy, the world\'s biggest soccer tournament, '
        'America\'s 250th birthday and a countdown to 2027. Every page has a short, kid-friendly caption about what happened.')
BULLETS = ['30 pages: space, science, sports and celebrations from 2026', 'A short caption on every page to read together',
           'A "My best memory of 2026" page to write and draw', 'Big, clear lines for ages 4 to 8',
           'One picture per page, blank backs so markers do not bleed', 'Large 8.5 x 11 in pages']

def head(w, h):
    return (f'<!doctype html><html><head><meta charset="utf-8"><link href="{FONTS}" rel="stylesheet"><style>'
            f'@page{{size:{w}in {h}in;margin:0}}*{{margin:0;padding:0;box-sizing:border-box}}html,body{{background:#fff}}'
            f'.pg{{width:{w}in;height:{h}in;position:relative;overflow:hidden;page-break-after:always;font-family:Nunito}}'
            '.full{position:absolute;inset:0;width:100%;height:100%}'
            '.c{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:1in}'
            '</style></head><body>')

def img(n): return f'<div class="pg"><img class="full" src="file://{PG}/p-{n:03d}.png"></div>'
BLANK = '<div class="pg"></div>'

def interior():
    o = [head(8.5, 11), img(1)]
    o.append('<div class="pg"><div class="c" style="justify-content:flex-end;padding-bottom:1.2in;font:400 .14in/1.6 Nunito;color:#333">'
             "<p>Emma &amp; Bailey's Amazing 2026: A Year Around the World</p><p>Copyright © 2026 Dog Lovers. All rights reserved.</p>"
             '<p>The pictures are artistic drawings for kids, not photos of real people or places.</p>'
             '<p>No part of this book may be copied or shared without written permission, except that the owner of this copy may photocopy pages for their own personal use.</p>'
             f'<p>More books: {e(STORE)}</p></div></div>')
    o += [img(2), BLANK]
    for n in range(3, 33): o += [img(n), BLANK]
    o += [img(33), BLANK]
    o.append('<div class="pg"><div class="c"><div style="font:800 .55in Nunito">Great job!</div>'
             '<div style="font:600 .22in/1.5 Nunito;margin-top:.3in;max-width:6in">You colored the whole year of 2026 with Emma and Bailey. '
             'Happy New Year, and may 2027 be full of fun, kindness and adventure! If you enjoyed this book, a short review on Amazon helps other families find it.</div>'
             f'<div style="font:800 .22in Nunito;margin-top:.5in">More coloring books: {e(STORE)}</div></div></div>')
    o.append(BLANK)
    return ''.join(o) + '</body></html>'

def cover():
    th = ''.join(f'<img src="file://{PG}/p-{n:03d}.png" style="width:1.45in;height:1.877in;background:#fff;border:.03in solid #fff;border-radius:.06in;box-shadow:0 .03in .1in rgba(0,0,0,.3)">'
                 for n in (3, 7, 9, 17, 22, 31))
    bul = ''.join(f'<li>{e(x)}</li>' for x in BULLETS)
    back = ('<div style="position:absolute;left:0;top:0;width:8.625in;height:11.25in;background:linear-gradient(#1d3a8a,#0f1f55);color:#fff">'
            '<div style="position:absolute;left:.75in;right:.65in;top:.75in">'
            "<div style=\"font:800 .46in/1.05 'Baloo 2';color:#ffd84a\">Amazing 2026</div>"
            f'<div style="font:400 .17in/1.55 Nunito;margin-top:.18in">{e(DESC)}</div>'
            f'<ul style="font:700 .155in/1.6 Nunito;margin:.16in 0 0 .25in">{bul}</ul>'
            f'<div style="display:grid;grid-template-columns:repeat(3,1.45in);gap:.22in;margin-top:.3in;justify-content:center">{th}</div></div>'
            '<div style="position:absolute;left:.75in;bottom:.75in;font:800 .17in Nunito;letter-spacing:.14em">DOG LOVERS</div>'
            f'<div style="position:absolute;left:.75in;bottom:.5in;font:600 .13in Nunito;opacity:.9">{e(STORE)}</div></div>')
    spine = f'<div style="position:absolute;left:8.625in;top:0;width:{SPINE}in;height:11.25in;background:#ffd84a"></div>'
    front = (f'<div style="position:absolute;left:{8.625 + SPINE}in;top:0;width:8.625in;height:11.25in;overflow:hidden;'
             f'background:url(file://{H}/out/cover.jpg) center/cover no-repeat"></div>')
    return head(CW, 11.25) + f'<div class="pg">{back}{spine}{front}</div></body></html>'

def listing():
    return '\n'.join([
        "KDP PAPERBACK LISTING: Emma & Bailey's Amazing 2026", '', 'Language: English',
        "Book title: Emma & Bailey's Amazing 2026",
        'Subtitle: A Year Around the World Coloring Book for Kids Ages 4-8: Special New Year 2027 Edition with 30 Pages of Space, Sports and Celebrations',
        'Series: Emma & Bailey (book 3)', 'Author: Dog Lovers  (pen name; leave contributors empty)', '', 'Description:', DESC + ' '
        'A fun New Year\'s Eve activity and a keepsake of the year for kids and families.', '',
        *[f'- {b}' for b in BULLETS], '',
        'Publishing rights: I own the copyright and I hold the necessary publishing rights.',
        'Primary audience: sexually explicit images or title = No.  Reading age: 4 to 8.',
        'Categories: 1) Juvenile Nonfiction > Activity Books > Coloring   2) Juvenile Nonfiction > Holidays & Celebrations > General',
        'Keywords (7 boxes):', '  1. 2026 year in review for kids', '  2. new years eve activities for kids', '  3. new year coloring book ages 4-8',
        '  4. space coloring book for kids', '  5. sports coloring book for kids', '  6. america 250th birthday kids', '  7. Emma and Bailey', '',
        'AI-generated content: YES. Images: "Entire work, with extensive editing" or the closest option; tool: "OpenAI GPT Image (via Higgsfield)". '
        'Text: YES, short captions written with AI help and checked by hand ("Some sections, with extensive editing"); tool: "Claude". Translations: NO.', '',
        'PRINT OPTIONS', 'ISBN: get a free KDP ISBN.', 'Print options: Black & white interior, white paper.',
        'Trim size: 8.5 x 11 in.  Bleed: No bleed.  Cover finish: Glossy.',
        f'Manuscript: interior.pdf ({PAGES} pages).  Cover: "Upload a cover you already have" -> cover.pdf (spine {SPINE} in, no spine text).', '',
        'PRICING: Amazon.com list price $9.99. Territories: all. Expanded Distribution: OFF.',
        'When it is live, send me the Amazon link and I will add the "Order the printed book on Amazon" button in the Dog Lovers store.', ''])

open(f'{OUT}/interior.html', 'w').write(interior()); open(f'{OUT}/cover.html', 'w').write(cover()); open(f'{OUT}/listing.txt', 'w').write(listing())
print('kdp pages', PAGES, 'spine', SPINE, 'cover width', CW)
