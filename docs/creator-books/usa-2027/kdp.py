# KDP paperback files for the USA 2027 series (based on year-2026/kdp.py).
#   python3 kdp.py <slug> <work dir>   (after build.py) -> <work>/out/<slug>/kdp/{interior,cover}.html + listing.txt
#   node kdp-render.cjs <work>/out/<slug>/kdp -> interior.pdf, cover.pdf
import html, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); e = html.escape
SLUG, WORK = sys.argv[1], sys.argv[2]
B = json.load(open(f'{HERE}/books/{SLUG}.json')); N = len(B['pages'])
OUT = f'{WORK}/out/{SLUG}'; PG = f'{OUT}/pages'; K = f'{OUT}/kdp'; os.makedirs(K, exist_ok=True)
FONTS = 'https://fonts.googleapis.com/css2?family=Nunito:wght@400;600;700;800&family=Baloo+2:wght@800&display=block'
STORE = 'www.doglovers.space'
PAGES = 4 + 2 * N + 2 + 2      # title, copyright, belongs-to, blank; N pages with blank backs; end page + blank; thank-you + blank
SPINE = round(PAGES * 0.002252, 4); CW = round(0.125 + 8.5 + SPINE + 8.5 + 0.125, 4)
FULL = f"Emma & Bailey's USA 2027: {B['sub']}"

META = {
 'states': dict(
   desc=("Buckle up for a coast-to-coast adventure! Emma and her puppy Bailey visit all 50 states, from Alabama's Moon rockets "
         "to Wyoming's wide open plains. Every page names the state capital and nickname and shares one fun, true fact to read "
         "together, so kids learn about America while they color."),
   bullets=['50 pages, one for every state, in A to Z order', 'Capital, nickname and a fun fact on every page',
            'A "My Favorite State" page to draw', 'Big, clear lines for ages 4 to 8',
            'One picture per page, blank backs so markers do not bleed', 'Large 8.5 x 11 in pages'],
   subtitle='50 States Road Trip Coloring Book for Kids Ages 4-8: Learn Every State Capital, Nickname and a Fun Fact',
   cats='1) Juvenile Nonfiction > Activity Books > Coloring   2) Juvenile Nonfiction > Places > United States',
   kw=['50 states coloring book for kids', 'united states geography for kids', 'state capitals for kids ages 4-8',
       'road trip activity book for kids', 'america coloring book 2027', 'learn the usa coloring book', 'Emma and Bailey'],
   thumbs=(3, 13, 20, 29, 43, 52)),
 'holidays': dict(
   desc=("Celebrate the whole year of 2027 with Emma and her puppy Bailey! From New Year's Day to New Year's Eve, kids color "
         "30 holidays and special days, from Valentine's Day, Easter and the Fourth of July to Halloween, Thanksgiving, Hanukkah, "
         "Christmas and Kwanzaa. Every page shows the real 2027 date and a short, kid-friendly line about the day."),
   bullets=['30 holidays and celebrations, January to December', 'The real 2027 date on every page',
            'A "My Favorite Holiday" page to draw', 'Big, clear lines for ages 4 to 8',
            'One picture per page, blank backs so markers do not bleed', 'Large 8.5 x 11 in pages'],
   subtitle='Holidays & Celebrations Coloring Book for Kids Ages 4-8: 30 Special Days with Their 2027 Dates',
   cats='1) Juvenile Nonfiction > Activity Books > Coloring   2) Juvenile Nonfiction > Holidays & Celebrations > General',
   kw=['holiday coloring book for kids', '2027 coloring book for kids', 'seasons and holidays activity book',
       'christmas halloween easter coloring', 'calendar coloring book kids 4-8', 'american holidays for kids', 'Emma and Bailey'],
   thumbs=(7, 11, 20, 26, 30, 31)),
 'parks': dict(
   desc=("Pack your backpack! Emma and her puppy Bailey explore 30 amazing national parks, from Yellowstone's geysers and the "
         "Grand Canyon to Denali, the Everglades and the giant sequoias. Every page tells kids where the park is and shares a "
         "fun, true fact about it, perfect for future hikers and road trips."),
   bullets=['30 national parks across America', 'Where it is and a fun fact on every page',
            'A "My Park Adventure" page to draw', 'Big, clear lines for ages 4 to 8',
            'One picture per page, blank backs so markers do not bleed', 'Large 8.5 x 11 in pages'],
   subtitle='National Parks Adventure Coloring Book for Kids Ages 4-8: 30 Parks with Fun Facts',
   cats='1) Juvenile Nonfiction > Activity Books > Coloring   2) Juvenile Nonfiction > Places > United States',
   kw=['national parks coloring book for kids', 'national parks for kids', 'nature coloring book ages 4-8',
       'camping activity book for kids', 'animals and nature coloring kids', 'junior ranger gift', 'Emma and Bailey'],
   thumbs=(3, 4, 10, 18, 22, 31)),
 'landmarks': dict(
   desc=("See America's most famous places with Emma and her puppy Bailey! Kids color 30 landmarks, from the Statue of Liberty "
         "and the Golden Gate Bridge to the Gateway Arch, the Liberty Bell, Mount Rushmore's neighbors and Route 66. Every page "
         "says where the landmark is and shares a fun, true fact from American history."),
   bullets=['30 famous American landmarks', 'Where it is and a fun history fact on every page',
            'A "My Landmark" page to draw', 'Big, clear lines for ages 4 to 8',
            'One picture per page, blank backs so markers do not bleed', 'Large 8.5 x 11 in pages'],
   subtitle='American Landmarks Coloring Book for Kids Ages 4-8: 30 Famous Places with History Facts',
   cats='1) Juvenile Nonfiction > Activity Books > Coloring   2) Juvenile Nonfiction > History > United States / General',
   kw=['american landmarks coloring book', 'us history for kids ages 4-8', 'statue of liberty coloring book',
       'famous places coloring book kids', 'america 2027 activity book', 'patriotic coloring book for kids', 'Emma and Bailey'],
   thumbs=(3, 4, 5, 15, 25, 32)),
}[SLUG]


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
             f'<p>{e(FULL)}</p><p>Copyright © 2026 Dog Lovers. All rights reserved.</p>'
             '<p>The pictures are artistic drawings for kids, not photos of real people or places. Dates and facts were checked before printing.</p>'
             '<p>No part of this book may be copied or shared without written permission, except that the owner of this copy may photocopy pages for their own personal use.</p>'
             f'<p>More books: {e(STORE)}</p></div></div>')
    o += [img(2), BLANK]
    for n in range(3, 3 + N): o += [img(n), BLANK]
    o += [img(3 + N), BLANK]
    o.append('<div class="pg"><div class="c"><div style="font:800 .55in Nunito">Great job!</div>'
             f'<div style="font:600 .22in/1.5 Nunito;margin-top:.3in;max-width:6in">You colored every page of {e(B["sub"])} with Emma and Bailey. '
             'If you enjoyed this book, a short review on Amazon helps other families find it.</div>'
             '<div style="font:700 .2in/1.5 Nunito;margin-top:.3in;max-width:6in">Collect the whole USA 2027 series: 50 States Road Trip, '
             'Holidays &amp; Celebrations, National Parks Adventure and American Landmarks.</div>'
             f'<div style="font:800 .22in Nunito;margin-top:.5in">More coloring books: {e(STORE)}</div></div></div>')
    o.append(BLANK)
    return ''.join(o) + '</body></html>'


def cover():
    th = ''.join(f'<img src="file://{PG}/p-{n:03d}.png" style="width:1.45in;height:1.877in;background:#fff;border:.03in solid #fff;border-radius:.06in;box-shadow:0 .03in .1in rgba(0,0,0,.3)">'
                 for n in META['thumbs'])
    bul = ''.join(f'<li>{e(x)}</li>' for x in META['bullets'])
    back = ('<div style="position:absolute;left:0;top:0;width:8.625in;height:11.25in;background:linear-gradient(#1d3a8a,#0f1f55);color:#fff">'
            '<div style="position:absolute;left:.75in;right:.65in;top:.75in">'
            f"<div style=\"font:800 .46in/1.05 'Baloo 2';color:#ff5a6a\">USA 2027</div>"
            f"<div style=\"font:800 .3in/1.1 'Baloo 2';color:#fff\">{e(B['sub'])}</div>"
            f'<div style="font:400 .17in/1.55 Nunito;margin-top:.18in">{e(META["desc"])}</div>'
            f'<ul style="font:700 .155in/1.6 Nunito;margin:.16in 0 0 .25in">{bul}</ul>'
            f'<div style="display:grid;grid-template-columns:repeat(3,1.45in);gap:.22in;margin-top:.3in;justify-content:center">{th}</div></div>'
            '<div style="position:absolute;left:.75in;bottom:.75in;font:800 .17in Nunito;letter-spacing:.14em">DOG LOVERS</div>'
            f'<div style="position:absolute;left:.75in;bottom:.5in;font:600 .13in Nunito;opacity:.9">{e(STORE)}</div></div>')
    spine = f'<div style="position:absolute;left:8.625in;top:0;width:{SPINE}in;height:11.25in;background:#d6283a"></div>'
    front = (f'<div style="position:absolute;left:{8.625 + SPINE}in;top:0;width:8.625in;height:11.25in;overflow:hidden;'
             f'background:url(file://{OUT}/cover.jpg) center/cover no-repeat"></div>')
    return head(CW, 11.25) + f'<div class="pg">{back}{spine}{front}</div></body></html>'


def listing():
    book_no = {'states': 4, 'holidays': 5, 'parks': 6, 'landmarks': 7}[SLUG]
    return '\n'.join([
        f'KDP PAPERBACK LISTING: {FULL}', '', 'Language: English',
        "Book title: Emma & Bailey's USA 2027", f"Subtitle: {META['subtitle']}",
        f'Series: Emma & Bailey (book {book_no})', 'Author: Dog Lovers  (pen name; leave contributors empty)', '', 'Description:',
        META['desc'], '', *[f'- {b}' for b in META['bullets']], '',
        'Publishing rights: I own the copyright and I hold the necessary publishing rights.',
        'Primary audience: sexually explicit images or title = No.  Reading age: 4 to 8.',
        f"Categories: {META['cats']}", 'Keywords (7 boxes):', *[f'  {i + 1}. {k}' for i, k in enumerate(META['kw'])], '',
        'AI-generated content: YES. Images: "Entire work, with extensive editing" or the closest option; tool: "OpenAI GPT Image (via Spark Studios)". '
        'Text: YES, short captions written with AI help and fact-checked by hand ("Some sections, with extensive editing"); tool: "Claude". Translations: NO.', '',
        'PRINT OPTIONS', 'ISBN: get a free KDP ISBN.', 'Print options: Black & white interior, white paper.',
        'Trim size: 8.5 x 11 in.  Bleed: No bleed.  Cover finish: Glossy.',
        f'Manuscript: interior.pdf ({PAGES} pages).  Cover: "Upload a cover you already have" -> cover.pdf (spine {SPINE} in, no spine text).', '',
        'PRICING: Amazon.com list price $8.99. Territories: all. Expanded Distribution: OFF.',
        'When it is live, send me the Amazon link and I will add the "Order the printed book on Amazon" button in the Dog Lovers store.', ''])


open(f'{K}/interior.html', 'w').write(interior()); open(f'{K}/cover.html', 'w').write(cover()); open(f'{K}/listing.txt', 'w').write(listing())
print(SLUG, 'kdp pages', PAGES, 'spine', SPINE, 'cover width', CW)
