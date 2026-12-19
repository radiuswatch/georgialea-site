#!/usr/bin/env python3
"""Facebook / Instagram ad for the Emma and Bailey movie site (doglovers.space/movie).

Makes, in OUT_DIR:
  reel.mp4      1080x1920 vertical video (~22 s) for Reels, Stories and the feed
  feed.jpg      1080x1350 still (4:5) for the feed
  story.jpg     1080x1920 still for Stories
Two versions: "mix" (all four adventures) and "dino" (The Lost Baby Dinosaur only).
Slogan: "The Gift That Never Gets Old". Style follows the site's Movie Premiere design (dark theater, gold). Only Emma, Bailey and Pip appear.

Usage: fb-ad.py SRC_DIR OUT_DIR [mix|dino]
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
    y = center(d, y + 26, 'Free preview first · $29.99', font('SemiBold', 34), MIST, w)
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


def outro():
    im = night(W, H)
    d = ImageDraw.Draw(im)
    art = Image.open(os.path.join(REPO, 'movie', 'img', 'adv-dinosaur.jpg')).convert('RGB')
    card, shadow = tilted_card(art, 520, 4)
    cx = (W - card.width) // 2
    im.paste(shadow, (cx + 10, 150), shadow)
    im.paste(card, (cx, 120), card)
    y = 120 + card.height + 40
    y = center(d, y, 'See a FREE preview', font('title', 84), WHITE)
    y = center(d, y, 'before you pay', font('title', 84), WHITE)
    y = center(d, y + 20, '5-minute movie · $29.99 · Cartoon or Real movie', font('SemiBold', 36), MIST)
    y = center(d, y + 10, '+ FREE 20-page coloring book', font('Bold', 42), GOLD)
    y = center(d, y, '+ FREE poster with their name', font('Bold', 42), GOLD)
    y = button(d, y + 40, 'Give the Gift of a Movie  →', size=50)
    center(d, y + 40, 'doglovers.space/movie', font('Bold', 46), WHITE)
    return im


def run(cmd):
    subprocess.run(cmd, check=True)


def main(src, out, name='mix'):
    v = VERSIONS[name]
    os.makedirs(out, exist_ok=True)
    tmp = os.path.join(out, 'parts')
    os.makedirs(tmp, exist_ok=True)
    still(1080, 1350, v).save(os.path.join(out, 'feed.jpg'), quality=92)
    still(1080, 1920, v).save(os.path.join(out, 'story.jpg'), quality=92)
    intro(v).save(os.path.join(tmp, 'intro.png'))
    outro().save(os.path.join(tmp, 'outro.png'))
    enc = ['-c:v', 'libx264', '-preset', 'slow', '-crf', '20', '-pix_fmt', 'yuv420p', '-r', '30',
           '-c:a', 'aac', '-b:a', '128k', '-ar', '44100', '-ac', '2']
    parts = []

    def card(png, sec, name):
        p = os.path.join(tmp, name + '.mp4')
        run(['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-t', str(sec), '-i', png,
             '-f', 'lavfi', '-t', str(sec), '-i', 'anullsrc=r=44100:cl=stereo',
             '-vf', f"scale=1080:1920,zoompan=z='1+0.0008*on':d=1:s=1080x1920:fps=30,fade=in:0:8",
             '-shortest'] + enc + [p])
        parts.append(p)

    card(os.path.join(tmp, 'intro.png'), 3.2, 'intro')
    for i, (f, cap, style, sec) in enumerate(v['clips']):
        ov = os.path.join(tmp, f'ov{i}.png')
        overlay_clip(cap, style).save(ov)
        p = os.path.join(tmp, f'clip{i}.mp4')
        run(['ffmpeg', '-v', 'error', '-y', '-ss', '0.6', '-t', str(sec), '-i', os.path.join(src, f), '-i', ov,
             '-filter_complex', '[0:v]scale=1080:-2,crop=1080:1920,fps=30[v];[v][1:v]overlay=0:0,fade=in:0:6[o];'
             '[0:a]volume=0.8,aresample=44100[a]', '-map', '[o]', '-map', '[a]'] + enc + [p])
        parts.append(p)
    card(os.path.join(tmp, 'outro.png'), 5.0, 'outro')
    lst = os.path.join(tmp, 'list.txt')
    with open(lst, 'w') as fh:
        fh.writelines(f"file '{p}'\n" for p in parts)
    run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst,
         '-af', 'loudnorm=I=-16:TP=-1.5', '-movflags', '+faststart'] + enc + [os.path.join(out, 'reel.mp4')])


if __name__ == '__main__':
    if len(sys.argv) not in (3, 4) or (len(sys.argv) == 4 and sys.argv[3] not in VERSIONS):
        sys.exit(__doc__)
    main(*sys.argv[1:])
