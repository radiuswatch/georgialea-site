# Print-shop files (Joseph 2026-12-04: "printable tri fold brochure ... along with the magic book at FedEx store ... exact file
# setup ... until we get it on Amazon").  python3 print.py -> out/print/*.html ; node render-print.cjs -> PDFs
#   fedex-cover.pdf   2 pages, color, 8.75 x 11.25 in (0.125 in bleed, trims to 8.5 x 11): front cover, back cover
#   fedex-inside.pdf  black and white, 8.5 x 11, single-sided: title, copyright, belongs-to, how-to, 24 designs, thank-you
#   brochure.pdf      2 pages, color, 11.25 x 8.75 in (0.125 in bleed, trims to 11 x 8.5), letter (C) tri-fold
import os, html
from build import H, head, front_panel, design_pages, HOWTO, INFO, MAGIC, STORE, DESC, e
O = os.path.join(H, 'out', 'print'); os.makedirs(O, exist_ok=True)
def w(n, s): open(os.path.join(O, n + '.html'), 'w').write(s)

# ---- book: cover with bleed (front + back) ----
thumbs = ''.join(f'<img src="file://{H}/pages/{k}.png" style="width:1.5in;height:2in;background:#fff;border:.03in solid #fff;border-radius:.06in;box-shadow:0 .03in .1in rgba(0,0,0,.25)">' for k in (101, 102, 201, 205, 209, 112))
back = ('<div style="position:absolute;inset:0;background:#1f6b3a;color:#fff">'
        '<div style="position:absolute;left:.85in;right:.85in;top:1in">'
        "<div style=\"font:800 .5in/1.05 'Baloo 2';color:#ffd84a\">The Magic Book</div>"
        f'<div style="font:400 .18in/1.55 Nunito;margin-top:.2in">{e(DESC)}</div>'
        f'<div style="display:grid;grid-template-columns:repeat(3,1.5in);gap:.3in;margin-top:.45in;justify-content:center">{thumbs}</div></div>'
        f'<div style="position:absolute;left:.85in;right:.85in;bottom:.9in;display:flex;align-items:center;gap:.3in">'
        f'<img src="file://{H}/out/qr-store.png" style="width:1.1in;height:1.1in;border:.06in solid #fff;border-radius:.06in">'
        f'<div style="font:700 .17in/1.5 Nunito">More coloring books and the printable PDF:<br><span style="font:800 .26in Nunito;color:#ffd84a">{STORE}</span><br>'
        'Watch the show on YouTube: <b>Emma and Bailey</b> (@Coloryourdog)</div></div>'
        '<div style="position:absolute;right:.85in;top:.55in;font:800 .15in Nunito;letter-spacing:.14em">DOG LOVERS</div></div>')
w('fedex-cover', head(8.75, 11.25) + f'<div class="pg">{front_panel(8.75, 11.25)}</div><div class="pg">{back}</div></body></html>')

# ---- book: inside, black and white like the Amazon print (Joseph 2026-12-04: color "just outside"), single-sided ----
o = [head(8.5, 11)]
o.append("<div class=\"pg\"><div class=\"c\"><div style=\"font:800 .5in 'Baloo 2'\">Emma &amp; Bailey</div><div style=\"font:800 .9in/1 'Baloo 2'\">The Magic Book</div>"
         '<div style="font:600 .26in/1.35 Nunito;margin-top:.25in;color:#333">Coloring Book · Volume 1<br>Color along with the show!</div>'
         '<div style="font:800 .2in Nunito;letter-spacing:.2em;margin-top:.8in">DOG LOVERS</div></div></div>')
o.append(f'<div class="pg"><div class="c" style="justify-content:flex-end;padding-bottom:1.2in;font:400 .14in/1.6 Nunito;color:#333">{INFO}'
         f'<p>Printed copy for personal use. More books: {e(STORE)}</p></div></div>')
o.append('<div class="pg"><div class="c"><div style="font:800 .5in Nunito">This book belongs to</div><div style="width:5.5in;border-bottom:.03in solid #111;margin-top:1.1in"></div></div></div>')
o.append(HOWTO); o += design_pages(False)
o.append('<div class="pg"><div class="c"><div style="font:800 .55in Nunito">Thank you!</div>'
         '<div style="font:600 .22in/1.5 Nunito;margin-top:.3in;max-width:6in">Emma and Bailey made it home, and you colored every page of the way. '
         'Look for Volume 2 for their next adventure!</div>'
         f'<div style="font:800 .22in Nunito;margin-top:.5in">More coloring books: {e(STORE)}</div></div></div>')
w('fedex-inside', ''.join(o) + '</body></html>')

# ---- tri-fold brochure: 11 x 8.5 + 0.125 bleed; letter fold, flap panel 3.625, others 3.6875 ----
B = 0.125; P1, P2, P3 = 3.6875, 3.6875, 3.625
css = (".pan{position:absolute;top:0;height:8.75in;overflow:hidden}.in{position:absolute;inset:.45in .32in .42in .32in}"
       ".h{font:800 .34in/1.05 'Baloo 2';color:#1f6b3a}.t{font:600 .15in/1.5 Nunito;color:#222}.y{color:#c98a00}"
       ".th{width:.95in;height:1.22in;object-fit:contain;background:#fff;border:.02in solid #ddd;border-radius:.05in}")
def pan(x, wd, body, bg='#fff'):
    return f'<div class="pan" style="left:{x}in;width:{wd}in;background:{bg}"><div class="in">{body}</div></div>'
# outside, left to right: flap (folds in) | back | front.  Each edge panel carries the 0.125 bleed.
flap = ("<div class=\"h\">Meet Emma<br>&amp; Bailey</div>"
        f'<img src="file://{H}/pages/205.png" style="width:100%;height:2.7in;object-fit:contain;margin:.12in 0">'
        '<div class="t">Emma and her puppy Bailey are lost in Berry Woods after a storm. In an old cabin they find '
        '<b>The Magic Book</b>: every page Emma colors turns into a real path. One page at a time, they color their way home.</div>'
        '<div class="t" style="margin-top:.12in">Each episode, Emma colors a <b>Magic Page</b>. Your child colors the same page with her!</div>')
backp = ('<div style="text-align:center"><div class="h" style="font-size:.3in">Get the book</div>'
         f'<img src="file://{H}/out/qr-store.png" style="width:1.55in;height:1.55in;margin:.18in auto .1in;display:block">'
         '<div class="t">Scan for the coloring book<br>(printable PDF, instant download)</div>'
         f"<div style=\"font:800 .25in 'Baloo 2';color:#1f6b3a;margin:.14in 0\">{STORE}</div>"
         '<div style="border-top:.015in solid #cfe6d6;margin:.18in .2in"></div>'
         f'<img src="file://{H}/out/qr-youtube.png" style="width:1.05in;height:1.05in;margin:0 auto .08in;display:block">'
         '<div class="t">Watch the show on YouTube<br><b>Emma and Bailey</b> · @Coloryourdog</div>'
         '<div style="font:800 .12in Nunito;letter-spacing:.16em;margin-top:.3in;color:#1f6b3a">DOG LOVERS</div></div>')
front = (f'<div style="position:absolute;inset:0;background:#a6e3b8 url(file://{H}/raw/301.png) 48% bottom/auto 6.3in no-repeat"></div>'
         '<div style="position:absolute;left:0;right:0;top:0;height:3.7in;background:linear-gradient(#1f6b3a 0%,#2e8a4c 72%,rgba(46,138,76,0))"></div>'
         '<div style="position:absolute;left:.3in;right:.42in;top:.5in;text-align:center;color:#fff">'
         "<div style=\"font:800 .3in/1 'Baloo 2';text-shadow:0 .02in 0 #0b3d1f\">Emma &amp; Bailey</div>"
         "<div style=\"font:800 .5in/1 'Baloo 2';color:#ffd84a;-webkit-text-stroke:.016in #7a5200;paint-order:stroke fill;text-shadow:0 .04in .08in rgba(0,0,0,.35);margin-top:.05in\">The Magic Book</div>"
         '<div style="display:inline-block;margin-top:.12in;padding:.05in .16in;border-radius:1in;background:#fff;color:#1f6b3a;font:800 .12in Nunito;letter-spacing:.06em">COLORING BOOK · VOLUME 1</div>'
         '<div style="font:800 .15in Nunito;margin-top:.1in;text-shadow:0 .02in .05in rgba(0,0,0,.5)">Color along with the show!</div></div>'
         '<div style="position:absolute;right:.42in;bottom:.3in;color:#fff;font:800 .12in Nunito;letter-spacing:.12em;text-shadow:0 0 .06in rgba(0,0,0,.8)">DOG LOVERS</div>')
out_html = (f'<div class="pg">{pan(0, B + P3, flap, "#fff8dc")}{pan(B + P3, P2, backp)}'
            f'<div class="pan" style="left:{B + P3 + P2}in;width:{P1 + B}in">{front}</div></div>')
# inside, left to right: panel 1 | panel 2 | panel 3 (behind the flap)
steps = ''.join(f'<div style="display:flex;gap:.1in;margin-top:.16in"><div style="flex:none;width:.34in;height:.34in;border-radius:50%;background:#ffd84a;font:800 .2in/.34in Nunito;text-align:center">{i}</div><div class="t">{s}</div></div>'
                for i, s in enumerate(['Watch an episode of <b>Emma &amp; Bailey</b> on YouTube.', 'Emma says the page number: find that <b>Magic Page</b> in your book.',
                                        'Grab your crayons and color it with her!', 'Watch the next episode to see where the path goes.'], 1))
p1 = (f'<div class="h">How to color along</div>{steps}'
      '<div class="t" style="margin-top:.3in;padding:.14in;background:#fff;border-radius:.1in;border:.02in solid #b9dcc3"><b>Inside the book:</b> 12 Magic Pages, 12 story scenes, a "This book belongs to" page. Big, simple lines for ages 3 to 8, one picture per page.</div>'
      f'<img src="file://{H}/pages/202.png" style="width:100%;height:2.2in;object-fit:contain;margin-top:.2in">')
grid = ''.join(f'<div style="text-align:center"><img class="th" src="file://{H}/pages/{100 + k}.png"><div style="font:700 .1in Nunito;margin-top:.03in">Page {k}</div></div>' for k in range(1, 13))
p2 = (f'<div class="h">12 Magic Pages</div><div class="t" style="margin:.06in 0 .12in">The path home, one page per episode, plus 12 story scenes.</div>'
      f'<div style="display:grid;grid-template-columns:repeat(3,1fr);gap:.04in .06in">{grid}</div>')
p3 = ('<div class="h">Color Bailey!</div><div class="t" style="margin:.05in 0 .1in">A page from the book, just for you.</div>'
      f'<img src="file://{H}/pages/209.png" style="width:100%;height:5.6in;object-fit:contain;border:.02in dashed #9bc9a9;border-radius:.08in;background:#fff">')
in_html = f'<div class="pg">{pan(0, B + P1, p1, "#eef8f1")}{pan(B + P1, P2, p2)}{pan(B + P1 + P2, P3 + B, p3, "#fff8dc")}</div>'
w('brochure', head(11.25, 8.75, css) + out_html + in_html + '</body></html>')
print('ok')
