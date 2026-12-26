"""Spark Studios social media pictures (Joseph, 2026-12-25: "I need the spark icon and background for TikTok, facebook
and instagram"). Same look as the ads' end card: dark background with soft blue, purple and teal glows, and the
blue-to-purple Spark icon with the white four-point star (studio/img/favicon.svg).

Usage: python3 make_social.py OUTDIR
Writes:
  spark-profile-1080.png         profile picture for TikTok, Instagram and Facebook: the icon on the dark glow (round crop safe)
  spark-facebook-cover.png       Facebook cover 1640x624 (words kept in the middle, which phones show)
  spark-background-1080x1920.png tall background for TikTok and Instagram (stories, highlights, profile video)
  spark-highlight-1080.png       Instagram story highlight cover (the icon alone, round crop safe)
  spark-youtube-banner.jpg       YouTube banner 2560x1440 (words inside the 1546x423 middle that phones show)
No prices and no email address (CLAUDE.md rules 8 and 13: "Create", never "Make")."""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

F_XB = '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'
F_B = '/usr/share/fonts/opentype/inter/Inter-Bold.otf'
F_SB = '/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'
BASE = (8, 11, 22)
BLUE, PURPLE, PINK, TEAL, MINT = (59, 130, 246), (139, 92, 246), (217, 70, 239), (20, 184, 166), (74, 222, 128)

def font(p, s): return ImageFont.truetype(p, s)

def glow_bg(w, h, spots):
    """Dark base with soft round glows: spots = [(x, y, radius, color, strength)] in 0..1 of the size."""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    img = np.ones((h, w, 3), np.float32) * np.array(BASE, np.float32)
    for x, y, r, c, a in spots:
        d = np.sqrt((xx - x * w) ** 2 + (yy - y * h) ** 2) / (r * max(w, h))
        k = np.clip(1 - d, 0, 1) ** 2 * a
        img += k[..., None] * (np.array(c, np.float32) - img) * 0.9
    return Image.fromarray(img.clip(0, 255).astype(np.uint8)).convert('RGBA')

def gradient(w, h, c1, c2, diag=True):
    t = (np.linspace(0, 1, w)[None, :] + np.linspace(0, 1, h)[:, None]) / 2 if diag else np.repeat(np.linspace(0, 1, w)[None, :], h, 0)
    arr = np.stack([c1[i] + (c2[i] - c1[i]) * t for i in range(3)], -1)
    return Image.fromarray(arr.clip(0, 255).astype(np.uint8))

def star_path(cx, cy, s):
    """The site's Spark star (favicon.svg path on a 32 grid, centered on 16,16), scaled so its height is s."""
    pts = [(16, 7), (18.6, 13.4), (25, 16), (18.6, 18.6), (16, 25), (13.4, 18.6), (7, 16), (13.4, 13.4)]
    k = s / 18
    return [(cx + (x - 16) * k, cy + (y - 16) * k) for x, y in pts]

def icon(size, radius=0.28, star=0.62):
    """The Spark icon: blue-to-purple rounded square with the white star. Returned with transparency."""
    g = gradient(size, size, BLUE, PURPLE).convert('RGBA')
    m = Image.new('L', (size, size), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, size - 1, size - 1), int(size * radius), fill=255)
    g.putalpha(m)
    ImageDraw.Draw(g).polygon(star_path(size / 2, size / 2, size * star), fill='white')
    return g

def shadowed(img, sprite, xy, blur=30, alpha=110):
    sh = Image.new('RGBA', img.size, (0, 0, 0, 0))
    sm = Image.new('RGBA', sprite.size, (0, 0, 0, alpha)); sm.putalpha(sprite.getchannel('A').point(lambda v: v * alpha // 255))
    sh.paste(sm, (xy[0], xy[1] + blur // 2), sm)
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur)))
    img.alpha_composite(sprite, xy)

def grad_text(img, xy, text, f, c1=BLUE, c2=PINK, anchor='la'):
    m = Image.new('L', img.size, 0); ImageDraw.Draw(m).text(xy, text, font=f, fill=255, anchor=anchor)
    bb = m.getbbox()
    if not bb: return
    g = Image.new('RGB', img.size); g.paste(gradient(bb[2] - bb[0], bb[3] - bb[1], c1, c2, diag=False), bb[:2])
    img.paste(g, (0, 0), m)

def brand(img, cx, y, s, center=True):
    """Icon + 'Spark Studios' as one line, s = text size; returns the bottom y."""
    d = ImageDraw.Draw(img); f = font(F_B, s)
    tw = d.textlength('Spark Studios', font=f); isz = int(s * 1.35); gap = int(s * 0.45)
    x = int(cx - (isz + gap + tw) / 2) if center else cx
    shadowed(img, icon(isz), (x, y), blur=int(s * 0.4))
    d.text((x + isz + gap, y + isz / 2), 'Spark Studios', font=f, fill='white', anchor='lm')
    return y + isz

def pill(img, cx, cy, text, s):
    d = ImageDraw.Draw(img); f = font(F_B, s); tw = d.textlength(text, font=f)
    w, h = tw + s * 1.8, s * 2.1
    d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), h / 2, fill=(10, 38, 30), outline=MINT, width=max(3, s // 12))
    d.text((cx, cy), text, font=f, fill=MINT, anchor='mm')

def profile(path, size=1080):
    """Joseph's pick (2026-12-25, "I like to use this one"): the icon on the dark glow background, the same as the highlight
    cover. The icon sits in the middle, so the round crop on TikTok, Instagram and Facebook keeps all of it."""
    highlight(path, size)

def highlight(path, size=1080):
    img = glow_bg(size, size, [(0.2, 0.15, 0.7, BLUE, 0.55), (0.9, 0.7, 0.6, PURPLE, 0.5), (0.4, 1.0, 0.5, TEAL, 0.35)])
    ic = icon(int(size * 0.46)); x = (size - ic.width) // 2
    shadowed(img, ic, (x, x), blur=40)
    img.convert('RGB').save(path)

def facebook_cover(path, w=1640, h=624):
    img = glow_bg(w, h, [(0.15, 0.1, 0.45, BLUE, 0.6), (0.85, 0.55, 0.45, PURPLE, 0.55), (0.5, 1.15, 0.35, TEAL, 0.4)])
    d = ImageDraw.Draw(img); cx = w // 2
    y = brand(img, cx, 70, 62)
    d.text((cx, y + 40), 'Create stunning', font=font(F_XB, 84), fill='white', anchor='ma')
    grad_text(img, (cx, y + 135), 'pictures, videos & Mini Dramas', font(F_XB, 70), anchor='ma')
    d.text((cx, y + 240), 'Easy for beginners. Powerful for pros.', font=font(F_SB, 38), fill=(203, 213, 225), anchor='ma')
    d.text((cx, y + 300), 'sparkstudiosai.com', font=font(F_B, 40), fill='white', anchor='ma')
    img.convert('RGB').save(path)

def tall_background(path, w=1080, h=1920):
    img = glow_bg(w, h, [(0.15, 0.08, 0.55, BLUE, 0.6), (0.95, 0.45, 0.5, PURPLE, 0.55), (0.45, 0.98, 0.45, TEAL, 0.45)])
    d = ImageDraw.Draw(img); cx = w // 2
    y = brand(img, cx, 640, 74)
    d.text((cx, y + 60), 'Create stunning', font=font(F_XB, 96), fill='white', anchor='ma')
    grad_text(img, (cx, y + 175), 'Mini Dramas', font(F_XB, 96), anchor='ma')
    d.text((cx, y + 320), 'Pictures · Videos · Voices · Music', font=font(F_SB, 46), fill=(203, 213, 225), anchor='ma')
    pill(img, cx, y + 470, 'Try it now', 52)
    d.text((cx, y + 600), 'sparkstudiosai.com', font=font(F_B, 58), fill='white', anchor='ma')
    img.convert('RGB').save(path)

def youtube_banner(path, w=2560, h=1440):
    """YouTube channel banner. Phones show only the middle 1546x423, so every word stays inside it; TVs show the whole glow."""
    img = glow_bg(w, h, [(0.2, 0.25, 0.4, BLUE, 0.6), (0.82, 0.6, 0.4, PURPLE, 0.55), (0.5, 0.95, 0.3, TEAL, 0.4)])
    d = ImageDraw.Draw(img); cx = w // 2; top = (h - 423) // 2
    y = brand(img, cx, top + 18, 54)
    d.text((cx, y + 22), 'Create stunning', font=font(F_XB, 76), fill='white', anchor='ma')
    grad_text(img, (cx, y + 104), 'pictures, videos & Mini Dramas', font(F_XB, 64), anchor='ma')
    d.text((cx, y + 196), 'Easy for beginners. Powerful for pros.  ·  sparkstudiosai.com', font=font(F_SB, 36), fill=(203, 213, 225), anchor='ma')
    img.convert('RGB').save(path, quality=92)

def x_header(path, w=1500, h=500):
    """X header (1500x500). The profile picture covers the bottom-left corner and phones trim the top and bottom a little,
    so the words sit in the middle band, moved right of the picture."""
    img = glow_bg(w, h, [(0.12, 0.2, 0.45, BLUE, 0.6), (0.88, 0.6, 0.5, PURPLE, 0.55), (0.55, 1.2, 0.35, TEAL, 0.4)])
    d = ImageDraw.Draw(img); cx = int(w * 0.58)
    y = brand(img, cx, 78, 44)
    d.text((cx, y + 22), 'Create stunning', font=font(F_XB, 62), fill='white', anchor='ma')
    grad_text(img, (cx, y + 92), 'pictures, videos & Mini Dramas', font(F_XB, 50), anchor='ma')
    d.text((cx, y + 168), 'Easy for beginners. Powerful for pros.', font=font(F_SB, 28), fill=(203, 213, 225), anchor='ma')
    img.convert('RGB').save(path, quality=92)

if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    profile(os.path.join(out, 'spark-profile-1080.png'))
    highlight(os.path.join(out, 'spark-highlight-1080.png'))
    facebook_cover(os.path.join(out, 'spark-facebook-cover.png'))
    tall_background(os.path.join(out, 'spark-background-1080x1920.png'))
    youtube_banner(os.path.join(out, 'spark-youtube-banner.jpg'))
    print('done', out)
