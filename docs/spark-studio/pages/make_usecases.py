"""Spark Studios search pages, one per thing people want to make (growth work, 2026-12-22).
Usage: python3 make_usecases.py <out-dir>   -> writes <slug>.html for each page, plus sitemap.xml and robots.txt.
Upload them to studio/. Each page's button goes to ./?goal=<goal>&s=page-<slug>: until launch that shows the coming-soon
sign-up (the s tag records which page the person came from); after launch the studio opens with that goal set up."""
import sys, os, html
OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
SITE = 'https://sparkstudiosai.com'
PAGES = [
 dict(slug='ai-birthday-video', goal='bday', price='from 70¢', title='AI Birthday Video Maker',
      h1='Create a birthday video in minutes', kw='birthday video maker',
      lead='Cake, candles, balloons and confetti, with their name in it. Add their photo to put them in the party. No editing skills needed.',
      media=('video', 'img/party-scene.mp4', 'img/party-scene.jpg', 'Kids dancing at a colorful birthday party'),
      steps=['Tap <b>A birthday video</b> and type their name and age.', 'Add their photo if you want them in it.', 'See the price, tap Create, and share it in minutes.'],
      faq=[('How long is the video?', 'Most birthday videos are 5 to 10 seconds, perfect for texts, Facebook, Instagram and TikTok.'),
           ('Can I use a photo of the birthday person?', 'Yes. Add a clear photo of their face and they appear in the video.'),
           ('What size is it?', 'Pick tall for phones and stories, square for posts, or wide for TV and YouTube.')]),
 dict(slug='talking-photo', goal='talk', price='from $2.45', title='Talking Photo Maker',
      h1='Create a talking photo', kw='talking photo',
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
           ('What sizes can I create?', 'Square for shops and Instagram, tall for stories and Pinterest, wide for banners and websites.'),
           ('Can I use the photos to sell?', 'Yes. You can use what you create for your business. See our Terms.')]),
 dict(slug='photo-to-video', goal='life', price='from 70¢', title='Photo to Video with AI',
      h1='Turn any photo into a moving video', kw='photo to video',
      lead='Add a photo and it comes to life with gentle movement, smiles and a slow camera move. Old family photos, pets, products and places all work.',
      media=('video', 'img/video-real.mp4', 'img/video-poster.jpg', 'A still photo turned into a moving video'),
      steps=['Tap <b>Bring a photo to life</b> and add your photo.', 'Keep our suggested movement or describe your own.', 'See the price, tap Create, and share your video.'],
      faq=[('Does it work with old photos?', 'Yes. Clear photos work best. You can sharpen an old photo first with Create a sharper photo.'),
           ('How long is the video?', 'Usually 5 or 10 seconds. You can continue a scene for a longer video.'),
           ('What if the movement looks strange?', 'Tap Fix it under the video and pick "Movement looks strange". We set up a new try for you.')]),
 dict(slug='coloring-book-maker', goal='book', price='from $6', title='Coloring Book Maker',
      h1='Create a personalized coloring book', kw='coloring book maker',
      lead='A kids\' coloring book with their name on the cover and pages about the things they love. Ready to print at home or sell on Amazon.',
      media=('img', 'img/book-coloring.jpg', '', 'Cover of a personalized dog coloring book'),
      steps=['Tap <b>A kids\' book or coloring book</b> and say who it\'s for and what they love.', 'Check the page plan before anything is drawn.', 'We create the pages and a print-ready file.'],
      faq=[('Can I sell the books I create?', 'Yes. The files are created to print, including on Amazon KDP. See our Terms.'),
           ('How many pages?', '20 pages, plus the cover. Picture books with a story are 20 pages too.'),
           ('Can I check it before the pictures are created?', 'Yes. You read the page plan first and can change it before anything is drawn.')]),
 dict(slug='ai-book-author', goal='book', price='from $3', title='AI Book Author for Amazon KDP',
      h1='Write and publish your own book', kw='Amazon KDP book',
      lead='Kids\' picture books, coloring books, full novels and book covers, created as print-ready files you can upload to Amazon KDP. No writing or design experience needed.',
      meta='Create a kids\' picture book, coloring book or full novel with print-ready files for Amazon KDP: interior PDF, paperback cover with spine and a Kindle eBook cover. From $3, no subscription needed.',
      media=('img', 'img/book-author-3.jpg', '', 'Three real books created in Spark Studios: a novel, a picture book and a coloring book'),
      caption='Three real books created in Spark Studios: a novel, a picture book and a coloring book, each with print-ready files.',
      steps=['Tap <b>A kids\' book or coloring book</b> (or Book author in the tools) and pick a picture book, coloring book, novel or cover.', 'Type the title, your author name and what it is about. Check the plan before anything is created.', 'Download the interior PDF and the paperback cover with spine and bleed, sized for your trim and page count, plus an eBook cover.'],
      extra=[('Pick your book', '<ul class="pts">'
              '<li><b><a href="picture-book-maker.html">Kids\' picture book</a>, $9.50:</b> 20 full-color pages (8.5 x 8.5 in) with a picture on every page, in storybook painting, 3D animated or bright cartoon style. You read the story and can change any words before the pictures are created.</li>'
              '<li><b><a href="coloring-book-maker.html">Coloring book</a>, $6:</b> 20 pictures to color on 8.5 x 11 in pages, each on its own page. Big, simple pictures for kids or detailed patterns for adults.</li>'
              '<li><b><a href="ai-novel-writer.html">Novel</a>, $29.50:</b> about 40,000 words in 16 chapters, in your genre, for adults, teens or kids 8 to 12, in 5 x 8, 5.5 x 8.5 or 6 x 9 in. You read and change the chapter plan first.</li>'
              '<li><b><a href="ai-book-cover-maker.html">Book cover only</a>, $3:</b> for a book you already wrote. Any of 6 common trim sizes, 24 to 828 pages.</li></ul>'),
             ('What is in your download', '<ul class="pts">'
              '<li><b>interior.pdf:</b> the inside of the book, ready to upload as your manuscript.</li>'
              '<li><b>Paperback cover PDF:</b> back, spine and front with bleed, sized for your page count, with space left for Amazon\'s barcode.</li>'
              '<li><b>eBook cover</b> (1600 x 2560) and the front cover picture on its own.</li>'
              '<li><b>For novels:</b> a Kindle eBook file (EPUB) and the whole story as plain text, so you can edit it in your own program.</li>'
              '<li><b>HOW-TO-UPLOAD.txt:</b> the exact KDP settings for your book (trim size, bleed, paper and ink, page count), step by step.</li></ul>'),
             ('Your characters on every page', '<p>Save your child, your pet or your hero in the <a href="brand-vault.html">Brand Vault</a>, then tap up to 3 of them when you create a picture book. They keep the same look on every page, like the girl and her dog above.</p>')],
      faq=[('Can I sell the book on Amazon?', 'Yes. You own what you create and can sell it. The files are created for Amazon KDP paperbacks and eBooks. Amazon asks you to say that a book was created with AI when you upload it.'),
           ('What kinds of books can I create?', 'A kids\' picture book with a story (20 story pages, $9.50), a coloring book (20 pages, $6), a novel of about 40,000 words in 16 chapters ($29.50), or just a cover for a book you wrote ($3).'),
           ('Which sizes does it support?', 'Picture books are 8.5 x 8.5 in, coloring books 8.5 x 11 in, and novels 5 x 8, 5.5 x 8.5 or 6 x 9 in. A cover on its own can be any of 6 common KDP sizes, and the spine width is worked out from your page count.'),
           ('Can I change things before it is created?', 'Yes. You read the story or the chapter plan first and can change it before anything is drawn or written. You can also write your own back cover words, or let us write them.'),
           ('Do I get an ISBN?', 'No. Amazon KDP gives you a free ISBN for your paperback when you publish, or you can use your own.'),
           ('What if the cover has a spelling mistake?', 'Check the title and your name on the cover before you publish. You can create the cover again on its own for $3.'),
           ('What if something goes wrong?', 'If your book cannot be created, your credits come back to your account automatically.')]),
 dict(slug='ai-ad-maker', goal='adpack', price='10 ads for $1.20', title='AI Ad Maker for Small Business',
      h1='One product photo, 10 to 30 ready-to-post ads', kw='ad maker',
      lead='Add a photo of your product and get a pack of ads with different headlines, scenes and sizes for Facebook, Instagram, TikTok and your website. Your product stays exactly as it looks in the photo.',
      meta='Add one product photo and get 10, 20 or 30 ready-to-post ads, each with its own scene and headline, for Facebook, Instagram, TikTok and your website. No designer, no subscription needed.',
      media=('img', 'img/ad-pack-grid.jpg', '', 'Nine ads from one real Ad Pack: the same blue teddy bear in nine different scenes, each with its own headline'),
      caption='A real 10-ad pack created from one photo of a teddy bear, for a fictional brand. Nothing was edited afterwards.',
      extra=[('Every ad is different on purpose', '<p>People stop scrolling for something new. So instead of one ad, your pack gives you:</p><ul class="pts">'
              '<li><b>Different scenes:</b> a clean studio shot, the product in everyday use, a flat lay from above, outdoors in golden light, a hand holding it, a cozy home and more.</li>'
              '<li><b>Different headlines:</b> a benefit, a question, a feeling, a problem solved, a simple invitation. Each uses only what you typed.</li>'
              '<li><b>Different sizes:</b> tall, square and wide, so every app gets the right shape.</li></ul>'
              '<p>Post them all, see which ones people like, and keep using the winners.</p>'),
             ('Your product looks the same in every ad', '<p>Your product photo is saved in your <a href="brand-vault.html">Brand Vault</a> and every ad is created from it, so it is your real product, not a lookalike. Add your logo and up to 4 brand colors once and every pack uses them.</p>')],
      steps=['Tap <b>A pack of ads for my product</b> and add a clear photo of your product.', 'Type its name and one line about it (or tap Let AI help me write it). Add an offer and your logo if you like.', 'Pick 10, 20 or 30 ads and the sizes, see the price, and download every ad from Your creations.'],
      faq=[('How much does it cost?', '12¢ an ad: $1.20 for 10, $2.40 for 20 or $3.60 for 30. You see the price before anything is created, and any ad that fails is refunded.'),
           ('Will the headlines invent things?', 'No. Headlines use only what you typed. They never invent prices, discounts, reviews, awards or claims.'),
           ('Which sizes do I get?', 'Tall for TikTok, Reels, Shorts and stories, square for Instagram and Facebook posts, wide for websites and YouTube, or a mix of all three.'),
           ('Can I use my logo and brand colors?', 'Yes. Save your logo and up to 4 brand colors in the Brand Vault and they are used in your ads.'),
           ('Can I change a headline?', 'Yes. Tap Fix it on that ad, pick Words or letters are wrong, and type the headline you want. You see the price before it is created again.'),
           ('Do I need a logo?', 'No. Without one, the ads show your product, the headline and your brand name if you add it.'),
           ('Can I create video ads too?', 'Yes. Tap A video ad for my product for a slow, premium camera move around your product, from 70¢. Video ads and picture ads work well together.')]),
 dict(slug='business-suite', goal='brand', price='$100, one time', title='Digital Business Card, Letterhead and Envelope Set',
      h1='Your digital business card, letterhead and envelope, from one form', kw='digital business card',
      lead='Fill in one short form and get a digital business card designed for your business, plus a matching letterhead and envelope ready to print. One price, no monthly fee.',
      media=('img', 'img/business-suite.jpg', '', 'A sample digital business card, letterhead and envelope for a fictional bakery'),
      steps=['Tap <b>Business suite</b> and fill in your business name, your name and title, phone, email, website, address and a short slogan (or tap Let AI help me write it).', 'Add your logo and a photo of you if you like, and pick two brand colors.', 'Your letterhead and envelope are ready to download in minutes. Your digital card is designed for you and checked by a real person before it is sent to you.'],
      faq=[('What do I get?', 'A digital business card with its own link that opens on any phone, designed for your business, a letterhead as a print-ready PDF and a Word file to type your letters in, and a matching #10 envelope PDF.'),
           ('How much is it?', '$100 (10,000 credits), paid once. With a Business Studio Pass (see the Top up page) it is 10% off: $90.'),
           ('Can I change things?', 'Yes. Two rounds of changes are included free: send new details and we update your letterhead and envelope, and your card designer updates your card too.'),
           ('Does my card ever expire?', 'No. Your digital card stays online for good. It is yours.'),
           ('How do I share my card?', 'Send its link by text or email, or put it in your email signature and on your social media.')]),
 dict(slug='brand-vault', goal='pic', price='free to use', cta='Open my Brand Vault', title='Brand Vault: Keep Your Characters and Products the Same',
      h1='Your characters, products and logo, the same every time', kw='consistent character',
      lead='A common problem with AI pictures: your character or product looks different every time. Save a character, pet, product, logo or place once, and it keeps the same look in every picture and video you create.',
      meta='Save your character, pet, product, logo and brand colors once, then use them in pictures, videos, picture books and ads so they keep the same look every time. Free to use.',
      media=('img', 'img/brand-vault-match.jpg', '', 'The same girl and dog in four different scenes of one picture book, and the same teddy bear in four different ads'),
      caption='Real results: a girl and her dog saved once and used on every page of a picture book, and one product used in an Ad Pack.',
      steps=['Tap <b>+ Character</b>, <b>+ Product</b>, <b>+ Logo</b> or <b>+ Place or thing</b> and add a clear photo. Or tap <b>★ Save to Brand Vault</b> on any picture you created.', 'Give it a name, like "Max the beagle" or "Honey Balm". Add your brand colors with <b>🎨 Brand colors</b> if you like.', 'When you create, tap up to 3 saved items (up to 6 in talking scenes), or just write the name in your idea, like "Max at the beach".', 'They keep their look in your new picture, video, picture book or ad.'],
      extra=[('What people use it for', '<ul class="pts">'
              '<li><b>You or your family:</b> be the hero of your own storybook, birthday video or holiday card. (Only use photos of other people with their permission.)</li>'
              '<li><b>Your pet:</b> Max the beagle goes to the park, the beach and outer space, and it is still Max. Kids love books starring their own pet.</li>'
              '<li><b>Your product:</b> the same candle, t-shirt or jar of honey in every product photo and every ad: your real product, not a lookalike.</li>'
              '<li><b>Your brand:</b> save your logo and up to 4 brand colors once and your ads use them without you typing a color code.</li>'
              '<li><b>Your world:</b> a place that comes back again and again, like your shop, your house or a fantasy village, across a whole series.</li></ul>'),
             ('Built into the tools you use', '<p>Your saved items are right there when you create a picture, a video, a picture book or an <a href="ai-ad-maker.html">Ad Pack</a>. Created a picture you love? Tap <b>★ Save to Brand Vault</b> and that look is yours to use again.</p>'),
             ('Check the picture before the video', '<p>When a talking video uses your saved characters, keep <b>Check the opening picture first</b> ticked. For a small extra price (shown before you start) you see the first picture and can ask for a new one, before you pay for the video.</p>')],
      faq=[('Does the Brand Vault cost extra?', 'No. Saving and using your Brand Vault is free. You only pay for what you create.'),
           ('How many things can I save?', 'Up to 40 characters, products, logos and places, plus a brand name and 4 colors. Delete one any time to free up room.'),
           ('How does it keep things looking the same?', 'Your saved photo is sent along as the guide for every new creation, so the face, colors and shape follow it.'),
           ('What is a good photo to save?', 'A clear, well-lit photo of one subject, facing the camera. For products, a plain background works best.'),
           ('Can I use it for my business?', 'Yes. Save your product and logo, then create product photos, Ad Packs and videos that all match.'),
           ('Who can see my Brand Vault?', 'Only you. It is saved in your account, and your photos are used only to create what you ask for. They are never used to train AI and never sold.'),
           ('Where else is it used?', 'In pictures, videos, picture books and the Ad Pack, so your mascot or product looks the same everywhere.')]),
 dict(slug='ai-book-cover-maker', goal='book', bk='cover', price='$3', title='AI Book Cover Maker for KDP',
      h1='A print-ready book cover in minutes', kw='book cover maker',
      lead='A full paperback cover (front, spine and back, with bleed) plus an eBook cover, sized for your trim size and page count. Ready for Amazon KDP.',
      media=('img', 'img/cover-wrap.jpg', '', 'A full paperback cover created in Spark Studios: back cover text, spine and front'),
      caption='A real paperback cover from Spark Studios: back, spine and front in one file. The white box is where Amazon prints the barcode.',
      steps=['Open <b>Book author</b> and tap <b>Book cover</b>.', 'Type your title, author name and what the book is about. Pick the trim size and page count.', 'Download the paperback cover PDF and the eBook cover, ready to upload.'],
      faq=[('How much is a cover?', '$3 for the paperback cover and the eBook cover together.'),
           ('Is the spine the right width?', 'Yes. The spine is worked out from your page count, and the cover includes the bleed KDP asks for.'),
           ('Which sizes are there?', '5 x 8, 6 x 9, 8 x 10, 8.5 x 8.5 and 8.5 x 11 inches.')]),
 dict(slug='picture-book-maker', goal='book', bk='picture', price='$9.50', title='Kids\' Picture Book Maker',
      h1='Create a kids\' picture book with your own story', kw='picture book maker',
      lead='A 20-page illustrated story book for children, with the same characters on every page. Print it at home, give it as a gift, or sell it on Amazon KDP.',
      media=('img', 'img/picture-book-pages.jpg', '', 'A real picture book created in Spark Studios: the cover and two illustrated pages with the story text'),
      caption='A real picture book created in Spark Studios: the same girl and dog on the cover and every page.',
      steps=['Open <b>Book author</b> and tap <b>Kids\' picture book</b>.', 'Type the title, your author name and what the story is about. Pick an art style, and characters from your Brand Vault if you have them.', 'Read the page plan, change it if you like, then we draw every page and create the print-ready files.'],
      faq=[('How much is a picture book?', '$9.50 for 20 illustrated pages plus the cover files.'),
           ('Which art styles are there?', 'Storybook painting, 3D animated movie, or bright cartoon.'),
           ('Will the characters look the same on every page?', 'Yes. Pick saved characters from your Brand Vault, or let us create them, and they stay the same throughout.')]),
 dict(slug='ai-novel-writer', goal='book', bk='novel', price='$29.50', title='AI Novel Writer: A Full Book, Ready for KDP',
      h1='Write a full novel from your idea', kw='novel writer',
      lead='Tell us the idea and get a complete novel of about 40,000 words in 16 chapters, with a cover, laid out as a print-ready paperback and an eBook.',
      media=('img', 'img/novel-pages.jpg', '', 'A real novel created in Spark Studios: the cover and two typeset pages from chapter 1'),
      caption='A real novel created in Spark Studios: the cover and the first pages of chapter 1, ready to print.',
      steps=['Open <b>Book author</b> and tap <b>Novel</b>.', 'Type the title, your author name and the idea. Pick the genre, the readers (adults, teens or kids 8 to 12) and the book size.', 'Read the chapter plan, change it if you like, then we write the book and create the interior, cover and eBook files.'],
      faq=[('How long is the novel?', '16 chapters, about 40,000 words. That is $29.50 for the whole book with its cover.'),
           ('Which genres can I pick?', 'Mystery, thriller, romance, fantasy, science fiction, adventure, historical, literary, horror, comedy, family drama and inspirational.'),
           ('Can I sell it?', 'Yes. You own what you create. When you upload to Amazon KDP, Amazon asks you to say the book was created with AI.')]),
 dict(slug='mini-dramas', goal='drama', soon=True, custom=True, price='Coming soon', cta='Open the studio', title='Mini Dramas',
      h1='Create your own mini drama series', kw='mini drama',
      lead='Short vertical dramas with real-looking actors, natural voices and lip sync. Type your story idea, meet your cast, hear their voices, and get a finished episode with music and titles.',
      meta='Coming soon to Spark Studios: turn a story idea into a vertical mini drama episode with real-looking actors, natural voices, lip sync, music and titles. Your cast keeps the same face and voice in every episode.',
      media=('video', 'img/mini-drama.mp4', 'img/mini-drama.jpg', 'A scene from The Shoeshine Boy, a mini drama created in Spark Studios'),
      caption='From our test episode, The Shoeshine Boy: every face, voice and shot was created in Spark Studios.',
      steps=['Type your story idea, or pick a ready-to-use plot, like a hidden billionaire or a long-lost son.', 'Meet your cast: see each actor and hear their voice before anything else is created.', 'Get a finished episode with music, titles and "To be continued". Then create the next one with the same cast.'],
      extra=[('Same cast, every episode', '<p>Your actors are saved in your <a href="brand-vault.html">Brand Vault</a> with their face <b>and</b> their voice, so they look and sound the same from the first episode to the last.</p>'),
             ('Checked before you see it', '<p>Every shot is checked for lip sync, the right words, faces that stay the same and natural movement. Shots that fail are fixed before your episode is put together.</p>'),
             ('While you wait', '<p>Mini Dramas is in testing now. You can already create the pieces yourself: talking scenes in <b>Video</b>, your cast in the <a href="brand-vault.html">Brand Vault</a>, and a finished episode with the <b>Episode builder</b>.</p>')],
      faq=[('When can I use it?', 'Mini Dramas is in testing now. It will appear in the studio menu as soon as it is ready. You can already create talking scenes and join them with the Episode builder.'),
           ('How long is an episode?', 'Our test episode is about 2 minutes, the length of a typical vertical drama episode. Longer episodes are planned.'),
           ('Will the voices sound natural?', 'Yes. Each actor speaks with a natural voice that is saved with them, so it stays the same in every scene.'),
           ('Can I use my own story?', 'Yes. Type your idea in plain words, or start from a ready-to-use plot and change it.'),
           ('Can I post my episodes?', 'Yes, you can post what you create on TikTok, YouTube Shorts, Instagram Reels and Facebook. Only use real people\'s faces or voices with their permission.'),
           ('What will it cost?', 'You will see the full price before anything is created, like every Spark Studios tool. Credits never expire.')]),
 dict(slug='ai-picture-generator', goal='pic', price='from 5¢', title='AI Picture Generator for Beginners',
      h1='Create a picture from your words', kw='AI picture generator',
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
    go = f'./?goal={p["goal"]}' + (f'&amp;bk={p["bk"]}' if p.get('bk') else '') + f'&amp;s=page-{p["slug"]}'
    if p.get('soon'): go = f'./?s=page-{p["slug"]}'   # not open yet: the button opens the studio's other tools
    note = ('In testing now. Until it opens, every other tool in the studio is ready to use.' if p.get('soon')
            else 'No subscription needed. You see the price before you create anything.')
    faq = ''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q, a in p['faq'])
    others = ''.join(f'<a href="{o["slug"]}.html">{o["title"]}</a>' for o in PAGES if o is not p)
    ld = ('{"@context":"https://schema.org","@type":"FAQPage","mainEntity":[' + ','.join(
        '{"@type":"Question","name":%s,"acceptedAnswer":{"@type":"Answer","text":%s}}' % (__import__('json').dumps(q), __import__('json').dumps(a)) for q, a in p['faq']) + ']}')
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8">
<script>try{{document.cookie="humans_21909=1; path=/; max-age=31536000; SameSite=Lax"}}catch(e){{}}</script>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{p['title']}{'' if p.get('soon') else ': ' + p['price'].replace('from','From') + ', No Experience Needed'} · Spark Studios</title>
<meta name="description" content="{e(p.get('meta') or p['lead'])}">
<link rel="canonical" href="{SITE}/{p['slug']}.html">
<meta property="og:title" content="{e(p['h1'])} · Spark Studios"><meta property="og:description" content="{e(p.get('meta') or p['lead'])}">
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
.cap{{text-align:center;font-size:14px}}.pts{{padding-left:20px;margin:0 0 14px}}.pts li{{margin:8px 0}}section p{{max-width:760px}}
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
<a class="go" href="{go}">{p.get('cta', 'Create one now')}</a><p class="note">{note}</p></div>
<div><div class="media">{media}</div>{f'<p class="note cap">{p["caption"]}</p>' if p.get('caption') else ''}</div></div>
<section><h2>How it works</h2><ol class="steps">{''.join(f'<li>{s}</li>' for s in p['steps'])}</ol></section>
{''.join(f'<section><h2>{h}</h2>{b}</section>' for h, b in p.get('extra', []))}
<section><h2>Why beginners like Spark Studios</h2><ul class="why"><li>Plain words, no special prompts</li><li>Price shown first</li><li>Credits never expire</li><li>Failed creations give credits back</li><li>Fix it button for one-tap retries</li></ul></section>
<section><h2>Questions</h2>{faq}</section>
<section><h2>More things you can create</h2><div class="more">{others}</div></section>
<section class="cta"><h2>{'Get started today' if p.get('soon') else 'Ready to try it?'}</h2><p class="note" style="margin:0 0 20px">{'Mini Dramas is coming soon. Everything else is ready now.' if p.get('soon') else p['price'].capitalize() + '. No experience needed.'}</p><a class="go" href="{go}">{p.get('cta', 'Create one now')}</a></section>
</main>
<footer><div class="in"><span>© 2026 Spark Studios</span><span><a href="help.html">Help</a> · <a href="help.html#contact">Contact us</a> · <a href="terms.html">Terms</a> · <a href="terms.html#refunds">Refunds</a> · <a href="privacy.html">Privacy</a></span></div></footer>
<script>(function(){{try{{if(localStorage.getItem("tr-off")==="1")return;}}catch(x){{}}var b=JSON.stringify({{e:"view",r:document.referrer,s:"page-{p['slug']}"}});try{{if(navigator.sendBeacon&&navigator.sendBeacon("track.php",new Blob([b],{{type:"application/json"}})))return;}}catch(x){{}}fetch("track.php",{{method:"POST",body:b,keepalive:true}}).catch(function(){{}});}})();</script>
</body></html>
'''

for p in PAGES:
    if p.get('custom'):   # its own hand-made page in this folder (Mini Dramas: the coming-soon look, 2026-12-25)
        __import__('shutil').copy(os.path.join(os.path.dirname(os.path.abspath(__file__)), p['slug'] + '.html'), os.path.join(OUT, p['slug'] + '.html')); continue
    open(os.path.join(OUT, p['slug'] + '.html'), 'w').write(page(p))

# The Top up page (the studio's Top up buttons open it, 2026-12-24).
def topup_page():
    base = page(dict(PAGES[0], slug='topup', title='Top Up Spark Studios Credits', price='from $10',
                     lead='Top up from $10 or save every month with a Studio Pass. 1 credit = 1 cent, credits never expire, and failed creations give their credits back.'))
    head, rest = base.split('<main class="in">', 1)
    foot = rest.split('</main>', 1)[1]
    head = head.replace(head[head.index('<title>'):head.index('</title>') + 8], '<title>Top Up Credits: From $10, Credits Never Expire · Spark Studios</title>')
    i = head.index('<script type="application/ld+json">'); head = head[:i] + head[head.index('</script>', i) + 9:]   # the FAQ data belongs to the other page
    head = head.replace('</style>', """.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:14px}
.pk{display:flex;flex-direction:column;align-items:center;text-align:center;background:var(--card);border:1px solid var(--line);border-radius:20px;padding:24px 18px;transition:transform .15s,border-color .15s}
.pk:hover{border-color:var(--blue);transform:translateY(-2px)}.pk.pop{border:2px solid var(--blue)}.pk.ps{border-color:rgba(168,85,247,.5)}.pk.ps:hover{border-color:var(--violet)}
.pk .tag{font-size:13px;font-weight:700;border-radius:999px;padding:3px 12px;background:rgba(59,130,246,.2);color:#BFDBFE;min-height:1.6em}.pk.ps .tag{background:rgba(168,85,247,.22);color:#E9D5FF}
.pk .big{font:700 42px/1.1 'Space Grotesk',Inter,sans-serif;margin:10px 0 4px}.pk .big small{font-size:17px;color:var(--mut)}.pk .b{color:var(--ok);font-weight:700;margin:2px 0}.pk .c{color:var(--mut);margin:0 0 16px}
.pk .go{margin-top:auto;width:100%;justify-content:center;min-height:50px;font-size:17px}.buys{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px;list-style:none;padding:0;margin:0}
.buys li{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:16px 18px}.buys b{display:block;font:700 26px 'Space Grotesk',sans-serif;color:var(--cyan)}
</style>""")
    def card(id, price, name, credits, bonus, tag, kind):
        per = '<small>/mo</small>' if kind == 'ps' else ''
        cls = 'pk ' + kind + (' pop' if tag == 'Most popular' and kind == '' else '')
        return (f'<div class="{cls}"><span class="tag"{"" if tag else " style=\"visibility:hidden\" aria-hidden=\"true\""}>{tag or "&nbsp;"}</span><div class="big">{price}{per}</div><p class="b">{bonus}</p>'
                f'<p class="c">{credits}</p><a class="go" href="./?buy={id}">{name}</a></div>')
    packs = ''.join(card(*x, '') for x in [('p10', '$10', 'Top up $10', '1,000 credits', 'Standard rate', ''), ('p25', '$25', 'Top up $25', '2,500 credits', 'Standard rate', 'Most popular'),
                                           ('p50', '$50', 'Top up $50', '5,000 credits', 'Standard rate', ''), ('p100', '$100', 'Top up $100', '10,500 credits', '5% bonus', 'Best value')])
    passes = ''.join(card(*x, 'ps') for x in [('starter', '$9.99', 'Get the Starter Pass', '1,100 credits a month', '10% more than top-ups', ''),
                                             ('creator', '$24.99', 'Get the Creator Pass', '2,900 credits a month', '16% more than top-ups', 'Most popular'),
                                             ('business', '$49.99', 'Get the Business Pass', '6,000 credits a month', '20% more, plus 10% off the Business suite', 'Best for business')])
    faq = [('Do credits expire?', 'No. Credits from top-ups and from a Studio Pass never expire, even if you cancel the pass.'),
           ('What if a creation fails?', 'Its credits go back into your account automatically.'),
           ('How do I cancel a Studio Pass?', 'Tap your pass in the studio (next to Share &amp; earn), then Manage or cancel. The pass stops at the end of the month you already paid for. It renews every month until you cancel.'),
           ('Is paying safe?', 'Payments are handled by Stripe, a large payment company. We never see or keep your card number.'),
           ('Can I get a refund?', 'Purchases are final, as our <a href="terms.html#refunds">Terms</a> explain, but a creation that fails is always refunded in credits.'),
           ('Do I need an account?', 'Yes, so your credits are kept safe. Signing in takes a 6-digit code from your email, with no password.')]
    main = f"""<main class="in">
<div style="padding:30px 0 10px"><h1>Top up your credits</h1><p class="lead">1 credit = 1 cent. Credits never expire, and a creation that fails gives its credits back. Pay once with a top-up, or save every month with a Studio Pass.</p></div>
<section style="padding-top:10px"><h2>Top-ups</h2><div class="cards">{packs}</div><p class="note">Every new account also starts with free credits.</p></section>
<section><h2>Or save with a monthly Studio Pass</h2><p class="lead" style="margin-top:-6px">Extra credits every month. Cancel any time.</p><div class="cards">{passes}</div></section>
<section><h2>What $10 can create</h2><ul class="buys"><li><b>200</b>quick pictures (5¢ each)</li><li><b>14</b>five-second videos (from 70¢)</li><li><b>4</b>talking photos (from $2.45)</li><li><b>3</b>book covers ($3 each)</li></ul>
<p class="note">You always see the exact price before anything is created.</p></section>
<section><h2>Questions</h2>{''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q, a in faq)}</section>
<section class="cta"><h2>Want to look around first?</h2><p class="note" style="margin:0 0 20px">Try a free picture on the home page, no account needed.</p><a class="go" href="./#try">Try it free</a></section>
</main>"""
    return head + main + foot.replace('page-ai-', 'page-topup-x-', 0).replace(f's:"page-{PAGES[0]["slug"]}"', 's:"page-topup"')
open(os.path.join(OUT, 'topup.html'), 'w').write(topup_page())
urls = [''] + [p['slug'] + '.html' for p in PAGES] + ['topup.html', 'help.html', 'terms.html', 'privacy.html']
open(os.path.join(OUT, 'sitemap.xml'), 'w').write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + ''.join(f'<url><loc>{SITE}/{u}</loc></url>\n' for u in urls) + '</urlset>\n')
open(os.path.join(OUT, 'robots.txt'), 'w').write(f'User-agent: *\nDisallow: /api.php\nDisallow: /admin/\nDisallow: /preview.php\nAllow: /\nSitemap: {SITE}/sitemap.xml\n')
print('wrote', len(PAGES), 'pages + sitemap.xml + robots.txt')
