"""Spark Studios search pages, one per thing people want to make (growth work, 2026-12-22).
Usage: python3 make_usecases.py <out-dir>   -> writes <slug>.html for each page, plus sitemap.xml and robots.txt.
Upload them to studio/. Each page's button goes to ./?goal=<goal>&s=page-<slug>: until launch that shows the coming-soon
sign-up (the s tag records which page the person came from); after launch the studio opens with that goal set up."""
import sys, os, html
OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
SITE = 'https://sparkstudiosai.com'
PAGES = [
 dict(slug='ai-birthday-video', goal='bday', price='from 70¢', title='AI Birthday Video Maker',
      h1='Make a birthday video in minutes', kw='birthday video maker',
      lead='Cake, candles, balloons and confetti, with their name in it. Add their photo to put them in the party. No editing skills needed.',
      media=('video', 'img/party-scene.mp4', 'img/party-scene.jpg', 'Kids dancing at a colorful birthday party'),
      steps=['Tap <b>A birthday video</b> and type their name and age.', 'Add their photo if you want them in it.', 'See the price, tap Create, and share it in minutes.'],
      faq=[('How long is the video?', 'Most birthday videos are 5 to 10 seconds, perfect for texts, Facebook, Instagram and TikTok.'),
           ('Can I use a photo of the birthday person?', 'Yes. Add a clear photo of their face and they appear in the video.'),
           ('What size is it?', 'Pick tall for phones and stories, square for posts, or wide for TV and YouTube.')]),
 dict(slug='talking-photo', goal='talk', price='from $1.35', title='Talking Photo Maker',
      h1='Make a photo talk', kw='talking photo',
      lead='Add a face photo, type a message, and it says it out loud with natural lip movement. Great for birthday wishes, thank-yous and announcements.',
      media=('video', 'img/avatar2.mp4', 'img/avatar2-poster.jpg', 'A photo of a person speaking a message'),
      steps=['Tap <b>A talking photo</b> and add a clear face photo.', 'Type what they should say and pick a voice.', 'See the price, tap Create, and download the video.'],
      faq=[('Can I use anyone\'s photo?', 'Only photos you have the right to use, and only with the person\'s permission. See our Terms.'),
           ('Can I use my own voice?', 'Yes. You can upload a recording, or pick one of the ready voices.'),
           ('How long can the message be?', 'Short messages work best: a few sentences.')]),
 dict(slug='ai-product-photos', goal='biz', price='from 10¢', title='AI Product Photos',
      h1='Pro product photos from a phone picture', kw='product photo',
      lead='Put your product on a clean, professional background for your shop, Amazon listing, Etsy or ads. No studio, no lights, no photographer.',
      media=('img', 'img/product-hero.jpg', '', 'A teddy bear product photo on a clean mint background'),
      steps=['Tap <b>A product photo for my business</b> and add a photo of your product.', 'Pick a background style, or describe the one you want.', 'See the price, tap Create, and download a ready-to-post photo.'],
      faq=[('Will it change my product?', 'It keeps your product and changes the scene around it. Check the result before you use it, and use Fix it if something is off.'),
           ('What sizes can I make?', 'Square for shops and Instagram, tall for stories and Pinterest, wide for banners and websites.'),
           ('Can I use the photos to sell?', 'Yes. You can use what you make for your business. See our Terms.')]),
 dict(slug='photo-to-video', goal='life', price='from 70¢', title='Photo to Video with AI',
      h1='Turn any photo into a moving video', kw='photo to video',
      lead='Add a photo and it comes to life with gentle movement, smiles and a slow camera move. Old family photos, pets, products and places all work.',
      media=('video', 'img/video-real.mp4', 'img/video-poster.jpg', 'A still photo turned into a moving video'),
      steps=['Tap <b>Bring a photo to life</b> and add your photo.', 'Keep our suggested movement or describe your own.', 'See the price, tap Create, and share your video.'],
      faq=[('Does it work with old photos?', 'Yes. Clear photos work best. You can sharpen an old photo first with Make a photo sharper.'),
           ('How long is the video?', 'Usually 5 or 10 seconds. You can continue a scene to make it longer.'),
           ('What if the movement looks strange?', 'Tap Fix it under the video and pick "Movement looks strange". We set up a new try for you.')]),
 dict(slug='coloring-book-maker', goal='book', price='from $6', title='Coloring Book Maker',
      h1='Make a personalized coloring book', kw='coloring book maker',
      lead='A kids\' coloring book with their name on the cover and pages about the things they love. Ready to print at home or sell on Amazon.',
      media=('img', 'img/book-coloring.jpg', '', 'Cover of a personalized dog coloring book'),
      steps=['Tap <b>A kids\' book or coloring book</b> and say who it\'s for and what they love.', 'Check the page plan before anything is drawn.', 'We make the pages and a print-ready file.'],
      faq=[('Can I sell the books I make?', 'Yes. The files are made to print, including on Amazon KDP. See our Terms.'),
           ('How many pages?', '20 pages, plus the cover. Picture books with a story are 20 pages too.'),
           ('Can I check it before the pictures are made?', 'Yes. You read the page plan first and can change it before anything is drawn.')]),
 dict(slug='ai-book-author', goal='book', price='from $3', title='AI Book Author for Amazon KDP',
      h1='Write and publish your own book', kw='Amazon KDP book',
      lead='Kids\' picture books, coloring books, full novels and book covers, made as print-ready files you can upload to Amazon KDP. No writing or design experience needed.',
      media=('img', 'img/book-novel.jpg', '', 'A finished novel cover made with Spark Studios'),
      steps=['Tap <b>A kids\' book or coloring book</b> (or Book author in the tools) and pick a picture book, coloring book, novel or cover.', 'Type the title, your author name and what it is about. Check the plan before anything is made.', 'Download the interior PDF and the paperback cover with spine and bleed, sized for your trim and page count, plus an eBook cover.'],
      faq=[('Can I sell the book on Amazon?', 'Yes. You own what you make and can sell it. The files are made for Amazon KDP paperbacks and eBooks. Amazon asks you to say that a book was made with AI when you upload it.'),
           ('What kinds of books can I make?', 'A kids\' picture book with a story (20 pages, $9.50), a coloring book (20 pages, $6), a novel of about 40,000 words in 16 chapters ($29.50), or just a cover for a book you wrote ($3).'),
           ('Which sizes does it support?', 'Common KDP trim sizes: 5 x 8, 6 x 9, 8 x 10, 8.5 x 8.5 and 8.5 x 11 inches. The spine width is worked out from your page count.'),
           ('Can I change things before it is made?', 'Yes. You read the plan first and can change it before anything is drawn or written.')]),
 dict(slug='ai-picture-generator', goal='pic', price='from 5¢', title='AI Picture Generator for Beginners',
      h1='Make a picture from your words', kw='AI picture generator',
      lead='Describe what you want the way you\'d tell a friend, and get a picture in seconds: scenes, characters, logos, cards and art.',
      media=('img', 'img/cinematic.jpg', '', 'A girl and her puppy find a baby dinosaur in a forest'),
      steps=['Tap <b>A picture from my words</b>.', 'Say who or what, where it is, and the feeling.', 'See the price, tap Create, and download it.'],
      faq=[('Do I need to know special words?', 'No. Plain words work. Every goal starts with an example you can change.'),
           ('How much does it cost?', 'Pictures start at 5¢. You see the exact price before you create anything.'),
           ('What if it\'s not right?', 'Tap Fix it under the picture, pick what\'s wrong, and try again.')]),
]

CSS = open(os.path.join(os.path.dirname(__file__), 'usecase.css')).read() if os.path.exists(os.path.join(os.path.dirname(__file__), 'usecase.css')) else ''

def page(p):
    e = html.escape
    kind, src, poster, alt = p['media']
    media = (f'<video src="{src}" poster="{poster}" autoplay muted loop playsinline aria-label="{e(alt)}"></video>' if kind == 'video'
             else f'<img src="{src}" alt="{e(alt)}">')
    go = f'./?goal={p["goal"]}&amp;s=page-{p["slug"]}'
    faq = ''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q, a in p['faq'])
    others = ''.join(f'<a href="{o["slug"]}.html">{o["title"]}</a>' for o in PAGES if o is not p)
    ld = ('{"@context":"https://schema.org","@type":"FAQPage","mainEntity":[' + ','.join(
        '{"@type":"Question","name":%s,"acceptedAnswer":{"@type":"Answer","text":%s}}' % (__import__('json').dumps(q), __import__('json').dumps(a)) for q, a in p['faq']) + ']}')
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8">
<script>try{{document.cookie="humans_21909=1; path=/; max-age=31536000; SameSite=Lax"}}catch(e){{}}</script>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{p['title']}: {p['price'].replace('from','From')}, No Experience Needed · Spark Studios</title>
<meta name="description" content="{e(p['lead'])}">
<link rel="canonical" href="{SITE}/{p['slug']}.html">
<meta property="og:title" content="{e(p['h1'])} · Spark Studios"><meta property="og:description" content="{e(p['lead'])}">
<meta property="og:image" content="{SITE}/{poster or src}"><meta name="theme-color" content="#05070F">
<link rel="icon" href="img/favicon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="img/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&family=Space+Grotesk:wght@700&display=swap" rel="stylesheet">
<script type="application/ld+json">{ld}</script>
<style>
:root{{color-scheme:dark;--bg:#05070F;--card:rgba(255,255,255,.055);--line:rgba(255,255,255,.12);--ink:#F1F5FF;--mut:#A3AECB;--blue:#3B82F6;--cyan:#22D3EE;--violet:#A855F7;--pink:#EC4899;--ok:#6EE7B7}}
@media (prefers-color-scheme:dark){{:root:not([data-theme="light"]){{--bg:#05070F}}}}:root[data-theme="dark"]{{--bg:#05070F}}
*{{box-sizing:border-box;min-width:0}}html,body{{background:var(--bg)}}body{{margin:0;color:var(--ink);font:17px/1.65 Inter,system-ui,sans-serif;overflow-x:clip;
background:radial-gradient(ellipse 70% 40% at 20% 0,rgba(59,130,246,.28),transparent 70%),radial-gradient(ellipse 60% 40% at 90% 10%,rgba(168,85,247,.25),transparent 70%),var(--bg)}}
.in{{max-width:1080px;margin:0 auto;padding:0 16px}}a{{color:var(--cyan)}}
header .in{{display:flex;align-items:center;justify-content:space-between;padding-block:16px}}
.logo{{display:flex;align-items:center;gap:10px;font:700 19px 'Space Grotesk',Inter,sans-serif;color:var(--ink);text-decoration:none}}
.hero{{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,1fr);gap:40px;align-items:center;padding:30px 0 50px}}
h1,h2{{font-family:'Space Grotesk',Inter,sans-serif;letter-spacing:-.02em;line-height:1.08;margin:0}}
h1{{font-size:clamp(36px,5.6vw,60px)}}h2{{font-size:clamp(26px,3.6vw,36px);margin:0 0 18px}}
.lead{{color:var(--mut);font-size:19px;margin:18px 0 22px}}
.price{{display:inline-block;font:700 26px/1 'Space Grotesk',Inter,sans-serif;color:var(--ok);border:2px solid rgba(110,231,183,.55);border-radius:999px;padding:10px 18px;margin-bottom:22px;box-shadow:0 0 24px -6px rgba(110,231,183,.6)}}
.go{{display:inline-flex;align-items:center;min-height:56px;padding:0 26px;border-radius:14px;background:linear-gradient(100deg,var(--blue),var(--violet));color:#fff;font:700 18px Inter,sans-serif;text-decoration:none;box-shadow:0 10px 30px -8px rgba(168,85,247,.7)}}
.note{{color:var(--mut);font-size:15px;margin-top:12px}}
.media{{border-radius:22px;overflow:hidden;border:1px solid var(--line);background:#0A0F1F;box-shadow:0 40px 90px -30px rgba(59,130,246,.55)}}
.media img,.media video{{display:block;width:100%;height:auto;max-height:560px;object-fit:contain;margin:0 auto}}
section{{padding:40px 0}}.steps{{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px;list-style:none;padding:0;margin:0;counter-reset:s}}
.steps li{{background:var(--card);border:1px solid var(--line);border-radius:18px;padding:22px;counter-increment:s}}
.steps li::before{{content:counter(s);display:grid;place-items:center;width:38px;height:38px;border-radius:12px;margin-bottom:12px;font:700 18px 'Space Grotesk',sans-serif;background:linear-gradient(140deg,rgba(59,130,246,.5),rgba(168,85,247,.5))}}
.why{{display:flex;flex-wrap:wrap;gap:10px;list-style:none;padding:0;margin:0}}.why li{{border:1px solid var(--line);background:var(--card);border-radius:999px;padding:8px 16px;font-weight:600}}
details{{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:14px 18px;margin:10px 0}}summary{{font-weight:700;cursor:pointer}}details p{{color:var(--mut);margin:10px 0 2px}}
.more{{display:flex;flex-wrap:wrap;gap:10px}}.more a{{border:1px solid var(--line);border-radius:999px;padding:8px 16px;text-decoration:none;color:var(--ink);background:var(--card)}}
.cta{{text-align:center;border:1px solid var(--line);border-radius:26px;padding:40px 20px;background:radial-gradient(ellipse at top,rgba(59,130,246,.3),transparent 70%),var(--card)}}
footer{{border-top:1px solid var(--line);margin-top:40px;padding:24px 0 40px;color:var(--mut);font-size:15px}}footer .in{{display:flex;flex-wrap:wrap;gap:8px 18px;justify-content:space-between}}footer a{{color:inherit}}
@media(max-width:820px){{.hero{{grid-template-columns:minmax(0,1fr)}}.steps{{grid-template-columns:minmax(0,1fr)}}}}
</style></head><body>
<header><div class="in"><a class="logo" href="./"><svg width="32" height="32" viewBox="0 0 32 32" aria-hidden="true"><defs><linearGradient id="lg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#3B82F6"/><stop offset="1" stop-color="#A855F7"/></linearGradient></defs><rect width="32" height="32" rx="9" fill="url(#lg)"/><path d="M16 7l2.6 6.4L25 16l-6.4 2.6L16 25l-2.6-6.4L7 16l6.4-2.6z" fill="#fff"/></svg>Spark Studios</a><a href="{go}" style="font-weight:600">Get started</a></div></header>
<main class="in">
<div class="hero"><div><h1>{p['h1']}</h1><p class="lead">{p['lead']}</p><div class="price">{p['price']}</div><br>
<a class="go" href="{go}">Make one now</a><p class="note">No subscription. You see the price before you create anything.</p></div>
<div class="media">{media}</div></div>
<section><h2>How it works</h2><ol class="steps">{''.join(f'<li>{s}</li>' for s in p['steps'])}</ol></section>
<section><h2>Why beginners like Spark Studios</h2><ul class="why"><li>Plain words, no special prompts</li><li>Price shown first</li><li>Credits never expire</li><li>Failed creations give credits back</li><li>Fix it button for one-tap retries</li></ul></section>
<section><h2>Questions</h2>{faq}</section>
<section><h2>More things you can make</h2><div class="more">{others}</div></section>
<section class="cta"><h2>Ready to try it?</h2><p class="note" style="margin:0 0 20px">{p['price'].capitalize()}. No experience needed.</p><a class="go" href="{go}">Make one now</a></section>
</main>
<footer><div class="in"><span>© 2026 Spark Studios</span><span><a href="help.html">Help</a> · <a href="help.html#contact">Contact us</a> · <a href="terms.html">Terms</a> · <a href="terms.html#refunds">Refunds</a> · <a href="privacy.html">Privacy</a></span></div></footer>
<script>(function(){{try{{if(localStorage.getItem("tr-off")==="1")return;}}catch(x){{}}var b=JSON.stringify({{e:"view",r:document.referrer,s:"page-{p['slug']}"}});try{{if(navigator.sendBeacon&&navigator.sendBeacon("track.php",new Blob([b],{{type:"application/json"}})))return;}}catch(x){{}}fetch("track.php",{{method:"POST",body:b,keepalive:true}}).catch(function(){{}});}})();</script>
</body></html>
'''

for p in PAGES:
    open(os.path.join(OUT, p['slug'] + '.html'), 'w').write(page(p))
urls = [''] + [p['slug'] + '.html' for p in PAGES] + ['help.html', 'terms.html', 'privacy.html']
open(os.path.join(OUT, 'sitemap.xml'), 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + ''.join(f'<url><loc>{SITE}/{u}</loc></url>\n' for u in urls) + '</urlset>\n')
open(os.path.join(OUT, 'robots.txt'), 'w').write(f'User-agent: *\nDisallow: /api.php\nDisallow: /admin/\nDisallow: /preview.php\nAllow: /\nSitemap: {SITE}/sitemap.xml\n')
print('wrote', len(PAGES), 'pages + sitemap.xml + robots.txt')
