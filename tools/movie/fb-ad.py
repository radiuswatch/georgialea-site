#!/usr/bin/env python3
"""Facebook / Instagram ad for the Emma and Bailey movie site (doglovers.space/movie).

Makes, in OUT_DIR:
  reel.mp4      1080x1920 vertical video (~22 s) for Reels, Stories and the feed
  feed.jpg      1080x1350 still (4:5) for the feed
  story.jpg     1080x1920 still for Stories
  steps.jpg     1080x1920 how-it-works picture (also in the reel before the ending)
Versions: "mix" (all four adventures), "dino" (The Lost Baby Dinosaur), and one sample per adventure:
"christmas", "birthday", "berry" (both styles of that adventure).
Slogan: "The Gift That Never Gets Old". Style follows the site's Movie Premiere design (dark theater, gold). Only Emma, Bailey and Pip appear.

Usage: fb-ad.py SRC_DIR OUT_DIR [mix|dino|christmas|birthday|berry|SPEC.json]
  SPEC.json (the daily ad agent, tools/movie/ad-agent.sh): {"art", "hook": [..], "hook2": [..], "clips": [[file, caption, style], ..],
  "secs": 15}. With "secs" the reel is exactly that long: hook card, the clips sharing the middle, the ending card (no steps card).
  SRC_DIR holds the full-size 9:16 sample clips (704x1280):
  raw-christmas-real.mp4 dino-cartoon.mp4 raw-birthday-cartoon.mp4 dino-real2.mp4 raw-berry-woods-real.mp4
"""
import os, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(ROOT))
TITLE = os.path.join(ROOT, 'fonts', 'LuckiestGuy.ttf')
INTER = '/usr/share/fonts/opentype/inter/Inter-{}.otf'
GOLD, GOLD2, NIGHT, WHITE, MIST = (232, 182, 76), (255, 214, 120), (13, 11, 16), (255, 255, 255), (200, 190, 210)
W, H = 1080, 1920

VERSIONS = {
    'mix': {'art': 'adv-christmas.jpg', 'hook': ['Not another toy', 'to forget.'],
            'hook2': ['A movie where', 'YOUR child', 'is the hero.'],
            'clips': [  # file, caption, style, seconds
                ('raw-christmas-real.mp4', 'Christmas in Berry Woods', 'Real movie', 3.4),
                ('dino-cartoon.mp4', 'The Lost Baby Dinosaur', 'Cartoon', 3.4),
                ('raw-birthday-cartoon.mp4', "Bailey's Big Birthday Party", 'Cartoon', 3.4),
                ('dino-real2.mp4', 'The Lost Baby Dinosaur', 'Real movie', 3.4),
                ('raw-berry-woods-real.mp4', 'The Berry Woods Adventure', 'Real movie', 3.4)]},
    'dino': {'art': 'adv-dinosaur.jpg', 'hook': ['A baby dinosaur', 'is lost!'],
             'hook2': ['Only YOUR child', 'can help Pip', 'get home to Mom.'],
             'clips': [
                 ('dino-real2.mp4', 'Help baby Pip find Mom', 'Real movie', 4.4),
                 ('dino-cartoon.mp4', 'The Lost Baby Dinosaur', 'Cartoon', 4.4)]},
    # One sample Short per adventure, both styles (YouTube playlist "Emma & Bailey: Your Child's Own Movie")
    'christmas': {'art': 'adv-christmas.jpg', 'hook': ['Christmas in', 'Berry Woods'],
                  'hook2': ['starring', 'YOUR child'],
                  'clips': [('raw-christmas-real.mp4', 'Christmas in Berry Woods', 'Real movie', 4.4),
                            ('raw-christmas-cartoon.mp4', 'Christmas in Berry Woods', 'Cartoon', 4.4)]},
    'birthday': {'art': 'adv-birthday.jpg', 'hook': ["Bailey's Big", 'Birthday Party'],
                 'hook2': ['starring', 'YOUR child'],
                 'clips': [('raw-birthday-real.mp4', "Bailey's Big Birthday Party", 'Real movie', 4.4),
                           ('raw-birthday-cartoon.mp4', "Bailey's Big Birthday Party", 'Cartoon', 4.4)]},
    'berry': {'art': 'adv-berry-woods.jpg', 'hook': ['The Berry Woods', 'Adventure'],
              'hook2': ['starring', 'YOUR child'],
              'clips': [('raw-berry-woods-real.mp4', 'The Berry Woods Adventure', 'Real movie', 4.4),
                        ('raw-berry-woods-cartoon.mp4', 'The Berry Woods Adventure', 'Cartoon', 4.4)]},
}


def font(name, size):
    return ImageFont.truetype(TITLE if name == 'title' else INTER.format(name), size)


def center(d, y, text, f, fill, w=W, stroke=0, sfill=None):
    x = (w - d.textlength(text, font=f)) / 2
    d.text((x, y), text, font=f, fill=fill, stroke_width=stroke, stroke_fill=sfill)
    return y + f.size * 1.2


def night(w, h):
    """Dark theater background with a red glow at the top (matches premiere.css)."""
    bg = Image.new('RGB', (w, h), NIGHT)
    glow = Image.new('RGB', (w, h), NIGHT)
    ImageDraw.Draw(glow).ellipse((-w * .3, -h * .35, w * 1.3, h * .35), fill=(120, 24, 40))
    return Image.blend(bg, glow.filter(ImageFilter.GaussianBlur(w // 5)), .8)


def button(d, y, text, w=W, size=46):
    f = font('ExtraBold', size)
    tw = d.textlength(text, font=f)
    x0, x1 = (w - tw) / 2 - 50, (w + tw) / 2 + 50
    d.rounded_rectangle((x0, y, x1, y + size * 2.1), radius=size * 1.05, fill=GOLD)
    d.text(((w - tw) / 2, y + size * .5), text, font=f, fill=NIGHT)
    return y + size * 2.1


def tilted_card(img, width, angle):
    """Poster card with a gold edge, tilted, with a soft shadow (like the competitor's hero)."""
    h = int(img.height * width / img.width)
    card = Image.new('RGB', (width + 24, h + 24), GOLD)
    card.paste(img.resize((width, h), Image.LANCZOS), (12, 12))
    card = card.convert('RGBA').rotate(angle, expand=True, resample=Image.BICUBIC)
    shadow = Image.new('RGBA', card.size, (0, 0, 0, 0))
    shadow.putalpha(card.getchannel('A').point(lambda a: int(a * .6)))
    return card, shadow.filter(ImageFilter.GaussianBlur(28))


def still(w, h, v):
    im = night(w, h)
    d = ImageDraw.Draw(im)
    y = h * .045
    y = center(d, y, '★  STARRING YOUR CHILD  ★', font('Bold', 40), GOLD, w)
    y = center(d, y + 10, 'The Gift That', font('title', 92), WHITE, w)
    y = center(d, y - 8, 'Never Gets Old', font('title', 92), GOLD2, w)
    art = Image.open(os.path.join(REPO, 'movie', 'img', v['art'])).convert('RGB')
    cw = int(w * (.40 if h < 1500 else .62))
    card, shadow = tilted_card(art, cw, -5)
    cx, cy = (w - card.width) // 2, int(y + 20)
    im.paste(shadow, (cx + 10, cy + 24), shadow)
    im.paste(card, (cx, cy), card)
    y = cy + card.height + 30
    y = center(d, y, 'Your child stars in their own movie', font('Bold', 44), WHITE, w)
    y = center(d, y, 'with Emma and Bailey', font('Bold', 44), WHITE, w)
    y = button(d, y + 22, 'Give the Gift of a Movie  →', w)
    y = center(d, y + 26, 'Free preview first · $39.99', font('SemiBold', 34), MIST, w)
    center(d, y, 'FREE 20-page coloring book + poster with their name', font('SemiBold', 32), GOLD, w)
    return im


def overlay_clip(caption, style):
    """Transparent 1080x1920 layer drawn on top of each clip."""
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    top = Image.new('RGBA', (W, 380), (0, 0, 0, 0))
    for i in range(380):  # dark fade for legible text
        ImageDraw.Draw(top).line((0, i, W, i), fill=(0, 0, 0, int(150 * (1 - i / 380))))
    im.alpha_composite(top)
    bot = top.transpose(Image.FLIP_TOP_BOTTOM)
    im.alpha_composite(bot, (0, H - 380))
    d = ImageDraw.Draw(im)
    center(d, 90, 'YOUR CHILD + EMMA AND BAILEY', font('ExtraBold', 44), GOLD2, stroke=3, sfill=(0, 0, 0))
    center(d, 160, 'in their own movie', font('title', 64), WHITE, stroke=4, sfill=(0, 0, 0))
    center(d, H - 250, caption, font('title', 62), WHITE, stroke=4, sfill=(0, 0, 0))
    f = font('Bold', 36)
    tw = d.textlength(style, font=f)
    d.rounded_rectangle(((W - tw) / 2 - 26, H - 160, (W + tw) / 2 + 26, H - 100), radius=30, fill=GOLD)
    d.text(((W - tw) / 2, H - 152), style, font=f, fill=NIGHT)
    return im


def intro(v):
    im = night(W, H)
    d = ImageDraw.Draw(im)
    y = 560
    y = center(d, y, '★  THE GIFT THAT NEVER GETS OLD  ★', font('Bold', 46), GOLD)
    y += 30
    for t in v['hook']:
        y = center(d, y, t, font('title', 110), WHITE)
    y += 50
    for t in v['hook2']:
        y = center(d, y, t, font('title', 96), GOLD2)
    return im


def tile(size, content):
    """Rounded cream tile with a white edge holding a small picture."""
    t = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    m = Image.new('L', (size, size), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, size - 1, size - 1), radius=size // 7, fill=255)
    bg = Image.new('RGB', (size, size), (252, 246, 236))
    bg.paste(content, ((size - content.width) // 2, (size - content.height) // 2), content if content.mode == 'RGBA' else None)
    t.paste(bg, (0, 0), m)
    ImageDraw.Draw(t).rounded_rectangle((0, 0, size - 1, size - 1), radius=size // 7, outline=WHITE, width=8)
    return t


def step_art(frame, size=300):
    """Three small pictures: adventure cards, photo upload, the movie on a TV. No real child appears."""
    img = os.path.join(REPO, 'movie', 'img')
    # 1: four adventure cards held up like a phone screen
    a = Image.new('RGBA', (200, 250), (0, 0, 0, 0))
    da = ImageDraw.Draw(a)
    da.rounded_rectangle((0, 0, 199, 249), radius=26, fill=(25, 22, 32))
    for i, n in enumerate(['berry-woods', 'dinosaur', 'christmas', 'birthday']):
        c = Image.open(os.path.join(img, f'adv-{n}.jpg')).convert('RGB').resize((84, 112))
        a.paste(c, (12 + (i % 2) * 92, 10 + (i // 2) * 120))
    # 2: phone with a face outline and a gold upload arrow
    b = Image.new('RGBA', (220, 250), (0, 0, 0, 0))
    db = ImageDraw.Draw(b)
    db.rounded_rectangle((30, 10, 170, 245), radius=24, fill=(25, 22, 32))
    db.rounded_rectangle((40, 24, 160, 231), radius=14, fill=(235, 225, 240))
    db.ellipse((70, 60, 130, 120), fill=(180, 165, 195))
    db.pieslice((50, 125, 150, 225), 180, 360, fill=(180, 165, 195))
    db.ellipse((140, 0, 210, 70), fill=GOLD)
    db.polygon([(175, 14), (157, 36), (169, 36), (169, 56), (181, 56), (181, 36), (193, 36)], fill=NIGHT)
    # 3: the movie playing on a TV
    c = Image.new('RGBA', (250, 230), (0, 0, 0, 0))
    dc = ImageDraw.Draw(c)
    dc.rounded_rectangle((0, 0, 249, 190), radius=22, fill=(200, 140, 60))
    fr = frame.resize((214, 156)) if frame else Image.new('RGB', (214, 156), (60, 90, 60))
    c.paste(fr, (18, 17))
    dc.polygon([(112, 70), (112, 120), (150, 95)], fill=(255, 255, 255, 230))
    dc.rectangle((70, 190, 90, 225), fill=(150, 100, 40))
    dc.rectangle((160, 190, 180, 225), fill=(150, 100, 40))
    return [tile(size, a), tile(size, b), tile(size, c)]


def steps(frame):
    """How it works in three steps (our version of the competitor's diagram)."""
    im = night(W, H).convert('RGBA')
    d = ImageDraw.Draw(im)
    y = 230
    y = center(d, y, 'Your child\u2019s movie', font('title', 100), WHITE)
    y = center(d, y, 'in 3 easy steps', font('title', 100), GOLD2)
    rows = [('Pick an adventure', ['Dinosaurs, Christmas,', 'a birthday party and more.']),
            ('Add one photo', ['A clear photo of your', 'child\'s face is all it takes.']),
            ('Watch a free preview', ['See your child in the', 'movie before you pay.'])]
    y += 80
    for i, (art, (head, lines)) in enumerate(zip(step_art(frame), rows)):
        im.alpha_composite(art, (70, int(y)))
        d.ellipse((50, int(y) - 20, 130, int(y) + 60), fill=GOLD)
        f = font('Black', 46)
        d.text((90 - d.textlength(str(i + 1), font=f) / 2, int(y) - 7), str(i + 1), font=f, fill=NIGHT)
        ty = y + 60
        d.text((420, ty), head, font=font('ExtraBold', 50), fill=WHITE)
        for j, t in enumerate(lines):
            d.text((420, ty + 75 + j * 52), t, font=font('Medium', 38), fill=MIST)
        y += 380
    button(d, y + 10, 'Choose Their Adventure  →', size=50)
    return im.convert('RGB')


def outro(art='adv-dinosaur.jpg'):
    im = night(W, H)
    d = ImageDraw.Draw(im)
    art = Image.open(os.path.join(REPO, 'movie', 'img', art)).convert('RGB')
    card, shadow = tilted_card(art, 520, 4)
    cx = (W - card.width) // 2
    im.paste(shadow, (cx + 10, 150), shadow)
    im.paste(card, (cx, 120), card)
    y = 120 + card.height + 40
    y = center(d, y, 'See a FREE preview', font('title', 84), WHITE)
    y = center(d, y, 'before you pay', font('title', 84), WHITE)
    y = center(d, y + 20, '5-minute movie · $39.99 · Cartoon or Real movie', font('SemiBold', 36), MIST)
    y = center(d, y + 10, '+ FREE 20-page coloring book', font('Bold', 42), GOLD)
    y = center(d, y, '+ FREE poster with their name', font('Bold', 42), GOLD)
    y = button(d, y + 40, 'Give the Gift of a Movie  →', size=50)
    center(d, y + 40, 'doglovers.space/movie', font('Bold', 46), WHITE)
    return im


def run(cmd):
    subprocess.run(cmd, check=True)


def main(src, out, name='mix'):
    if name.endswith('.json'):
        import json
        v = json.load(open(name))
        name = 'spec'
    else:
        v = VERSIONS[name]
    total = float(v.get('secs') or 0)
    t_intro, t_outro = (2.5, 4.0) if total else (3.2, 5.0)
    if total:  # fixed length: the clips share what the two cards leave
        each = round((total - t_intro - t_outro) / len(v['clips']), 2)
        v['clips'] = [(c[0], c[1], c[2], each) for c in v['clips']]
    os.makedirs(out, exist_ok=True)
    tmp = os.path.join(out, 'parts')
    os.makedirs(tmp, exist_ok=True)
    still(1080, 1350, v).save(os.path.join(out, 'feed.jpg'), quality=92)
    still(1080, 1920, v).save(os.path.join(out, 'story.jpg'), quality=92)
    intro(v).save(os.path.join(tmp, 'intro.png'))
    outro(v['art'] if name not in ('mix',) else 'adv-dinosaur.jpg').save(os.path.join(tmp, 'outro.png'))
    fp = os.path.join(tmp, 'frame.png')
    run(['ffmpeg', '-v', 'error', '-y', '-ss', '2', '-i', os.path.join(src, 'dino-cartoon.mp4'), '-frames:v', '1', fp])
    st = steps(Image.open(fp).convert('RGB').crop((0, 300, 704, 813)))
    st.save(os.path.join(tmp, 'steps.png'))
    st.save(os.path.join(out, 'steps.jpg'), quality=92)
    enc = ['-c:v', 'libx264', '-preset', 'slow', '-crf', '23' if total else '20', '-pix_fmt', 'yuv420p', '-r', '30',
           '-c:a', 'aac', '-b:a', '128k', '-ar', '44100', '-ac', '2']
    parts = []

    def card(png, sec, name):
        p = os.path.join(tmp, name + '.mp4')
        run(['ffmpeg', '-v', 'error', '-y', '-framerate', '30', '-loop', '1', '-t', str(sec), '-i', png,
             '-f', 'lavfi', '-t', str(sec), '-i', 'anullsrc=r=44100:cl=stereo',
             '-vf', f"scale=1080:1920,zoompan=z='1+0.0008*on':d=1:s=1080x1920:fps=30,fade=in:0:8",
             '-shortest'] + enc + [p])
        parts.append(p)

    card(os.path.join(tmp, 'intro.png'), t_intro, 'intro')
    for i, (f, cap, style, sec) in enumerate(v['clips']):
        ov = os.path.join(tmp, f'ov{i}.png')
        overlay_clip(cap, style).save(ov)
        p = os.path.join(tmp, f'clip{i}.mp4')
        run(['ffmpeg', '-v', 'error', '-y', '-ss', '0.6', '-t', str(sec), '-i', os.path.join(src, f), '-i', ov,
             '-filter_complex', '[0:v]scale=1080:-2,crop=1080:1920,fps=30[v];[v][1:v]overlay=0:0,fade=in:0:6[o];'
             '[0:a]volume=0.8,aresample=44100[a]', '-map', '[o]', '-map', '[a]'] + enc + [p])
        parts.append(p)
    if not total:
        card(os.path.join(tmp, 'steps.png'), 4.5, 'steps')
    card(os.path.join(tmp, 'outro.png'), t_outro, 'outro')
    lst = os.path.join(tmp, 'list.txt')
    with open(lst, 'w') as fh:
        fh.writelines(f"file '{p}'\n" for p in parts)
    run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst,
         '-af', 'loudnorm=I=-16:TP=-1.5', '-movflags', '+faststart'] + enc + [os.path.join(out, 'reel.mp4')])


if __name__ == '__main__':
    if len(sys.argv) not in (3, 4) or (len(sys.argv) == 4 and sys.argv[3] not in VERSIONS and not sys.argv[3].endswith('.json')):
        sys.exit(__doc__)
    main(*sys.argv[1:])
