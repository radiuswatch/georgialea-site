#!/usr/bin/env python3
""""New Features" ads for the Emma and Bailey movie site (Joseph, 2026-12-31: "Let create the 3 ads with a tip banner that says
New Features"). Uses the movie site's new design (cream page, dark green ink, berry buttons, Familjen Grotesk, as movie/home.css);
every shot carries the berry "New Features" banner at the top.

Usage: nf-ad.py SPEC.json SRC_DIR OUT.mp4
  SPEC: {"hook": [..], "hook2": [..], "art": "adv-race.jpg",
         "shots": [[file, caption, seconds], ..]}   file = .mp4 (moving shot, plays its full action) or .jpg (still, slow zoom)
Shots blend with a 0.6 s crossfade (rule 24); stills about 3 s. Ends on the end card with prices, the "Try it today" button and the
web address, centred (rules 15, 21). Music: hero march at about -16 LUFS (rule 22).
"""
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(ROOT))
W, H, XF = 1080, 1920, 0.6
# The movie site's design (movie/home.css, 2026-12-31): cream page, dark green ink, berry buttons, Familjen Grotesk.
PAGE, PAPER, INK, SOFT, BERRY, LEAF, LINE = (251, 246, 236), (255, 255, 255), (29, 51, 40), (74, 93, 82), (179, 38, 58), (47, 107, 69), (230, 220, 203)
MUSIC = os.path.join(REPO, 'docs', 'emma-bailey', 'music', '6-hero-march.mp3')


def font(size, bold=False):
    return ImageFont.truetype(os.path.join(ROOT, 'fonts', f'FamiljenGrotesk-{700 if bold else 600}.ttf'), size)


def center(d, y, text, f, fill):
    d.text(((W - d.textlength(text, font=f)) / 2, y), text, font=f, fill=fill)
    return y + f.size * 1.18


def pill(d, y, text, size, fill=BERRY, color=PAPER, padx=48, pady=None, radius=None):
    f = font(size, True)
    tw = d.textlength(text, font=f)
    pady = pady or size * .55
    x0, x1 = (W - tw) / 2 - padx, (W + tw) / 2 + padx
    d.rounded_rectangle((x0, y, x1, y + size + 2 * pady), radius=radius or size * .45, fill=fill)
    d.text(((W - tw) / 2, y + pady - size * .12), text, font=f, fill=color)
    return y + size + 2 * pady


def star(d, cx, cy, r, fill):
    import math
    pts = [(cx + (r if k % 2 == 0 else r * .45) * math.sin(math.pi * k / 5), cy - (r if k % 2 == 0 else r * .45) * math.cos(math.pi * k / 5)) for k in range(10)]
    d.polygon(pts, fill=fill)


def banner(d, y=64):
    """The New Features tip banner: a berry tag like the site's buttons, with a gold star each side."""
    size, gap = 60, 58
    f = font(size, True)
    tw = d.textlength('New Features', font=f)
    x0, x1 = (W - tw) / 2 - gap - 56, (W + tw) / 2 + gap + 56
    h = size * 2.1
    d.rounded_rectangle((x0, y, x1, y + h), radius=27, fill=BERRY)
    d.text(((W - tw) / 2, y + size * .43), 'New Features', font=f, fill=PAPER)
    for cx in (x0 + 56, x1 - 56):
        star(d, cx, y + h / 2, 24, (255, 205, 80))
    return y + h


def overlay(caption):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    banner(d)
    lines = caption.split('|')
    f = font(66, True)
    bw = max(d.textlength(t, font=f) for t in lines) + 96
    bh = len(lines) * 80 + 60
    y0 = H - 140 - bh
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle(((W - bw) / 2, y0 + 10, (W + bw) / 2, y0 + bh + 10), radius=28, fill=(0, 0, 0, 70))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    d = ImageDraw.Draw(im)
    banner(d)
    d.rounded_rectangle(((W - bw) / 2, y0, (W + bw) / 2, y0 + bh), radius=28, fill=PAGE + (255,))
    y = y0 + 26
    for t in lines:
        y = center(d, y, t, f, INK) + 2
    return im


def card(path, width, radius=26):
    """Rounded picture with a soft shadow, like the site's cards."""
    art = Image.open(path).convert('RGB')
    h = int(art.height * width / art.width)
    art = art.resize((width, h), Image.LANCZOS)
    m = Image.new('L', (width, h), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, width - 1, h - 1), radius=radius, fill=255)
    out = Image.new('RGBA', (width + 80, h + 100), (0, 0, 0, 0))
    sh = Image.new('L', out.size, 0)
    ImageDraw.Draw(sh).rounded_rectangle((40, 60, 40 + width, 60 + h), radius=radius, fill=90)
    out.putalpha(sh.filter(ImageFilter.GaussianBlur(20)))
    out = Image.composite(out, Image.new('RGBA', out.size, (0, 0, 0, 0)), out.getchannel('A'))
    shadow = Image.new('RGBA', out.size, (0, 0, 0, 0)); shadow.putalpha(sh.filter(ImageFilter.GaussianBlur(20)))
    res = Image.new('RGBA', out.size, (0, 0, 0, 0)); res.alpha_composite(shadow)
    res.paste(art, (40, 40), m)
    return res


def intro(v):
    im = Image.new('RGB', (W, H), PAGE)
    d = ImageDraw.Draw(im)
    y = banner(d, 560) + 110
    for t in v['hook']:
        y = center(d, y, t, font(118, True), INK)
    y += 36
    for t in v['hook2']:
        y = center(d, y, t, font(78), BERRY)
    y += 50
    center(d, y, 'Emma and Bailey Movies', font(44), LEAF)
    return im


def outro(v):
    im = Image.new('RGB', (W, H), PAGE).convert('RGBA')
    d = ImageDraw.Draw(im)
    banner(d, 60)
    c = card(v['art'] if os.path.isabs(v['art']) else os.path.join(REPO, 'movie', 'img', v['art']), 470)
    im.alpha_composite(c, ((W - c.width) // 2, 190))
    d = ImageDraw.Draw(im)
    y = 190 + c.height
    y = center(d, y, 'See a free preview', font(84, True), INK)
    y = center(d, y - 4, 'before you pay', font(84, True), INK)
    y = center(d, y + 16, '1 child $39.99  ·  2 children $59.99  ·  3 children $79.99', font(36, True), LEAF)
    y = center(d, y + 4, 'Free coloring book and posters (PDF downloads)', font(36), SOFT)
    y = pill(d, y + 36, 'Try it today', 56, padx=70, radius=22)
    y = center(d, y + 28, 'doglovers.space/movie', font(54, True), INK)
    center(d, y + 2, 'Emma and Bailey Movies', font(36), LEAF)
    return im.convert('RGB')


def run(cmd):
    subprocess.run(cmd, check=True)


def main(spec, src, out):
    v = json.load(open(spec))
    if not v['art'].startswith('adv-'):
        v['art'] = os.path.join(src, v['art'])
    tmp = out + '.parts'
    os.makedirs(tmp, exist_ok=True)
    enc = ['-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p', '-r', '30', '-an']
    parts, lens = [], []

    def still(png, sec, name, zoom=0.0007):
        p = os.path.join(tmp, name + '.mp4')
        n = int(sec * 30)
        run(['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-framerate', '30', '-t', str(sec), '-i', png, '-vf',
             f"scale=2160:3840,zoompan=z='1+{zoom}*on':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s=1080x1920:fps=30"]
            + enc + ['-t', str(sec), p])
        parts.append(p); lens.append(sec)

    intro(v).save(os.path.join(tmp, 'intro.png'))
    still(os.path.join(tmp, 'intro.png'), 2.8, 'intro', 0.0004)
    for i, (f, cap, sec) in enumerate(v['shots']):
        ov = os.path.join(tmp, f'ov{i}.png')
        overlay(cap).save(ov)
        srcf = os.path.join(src, f)
        if f.endswith('.jpg'):
            base = Image.open(srcf).convert('RGB').resize((W, H), Image.LANCZOS).convert('RGBA')
            base.alpha_composite(Image.open(ov))
            png = os.path.join(tmp, f'shot{i}.png')
            base.convert('RGB').save(png)
            still(png, sec, f'shot{i}')
        else:
            p = os.path.join(tmp, f'shot{i}.mp4')
            run(['ffmpeg', '-v', 'error', '-y', '-t', str(sec), '-i', srcf, '-i', ov, '-filter_complex',
                 '[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,setsar=1[v];[v][1:v]overlay=0:0[o]',
                 '-map', '[o]'] + enc + [p])
            parts.append(p); lens.append(sec)
    outro(v).save(os.path.join(tmp, 'outro.png'))
    still(os.path.join(tmp, 'outro.png'), 4.6, 'outro', 0.0003)
    # crossfade chain
    ins, fc, prev, off = [], [], '[0:v]', 0.0
    for p in parts:
        ins += ['-i', p]
    for i in range(1, len(parts)):
        off += lens[i - 1] - XF
        lab = f'[x{i}]'
        fc.append(f'{prev}[{i}:v]xfade=transition=fade:duration={XF}:offset={off:.2f}{lab}')
        prev = lab
    total = sum(lens) - XF * (len(parts) - 1)
    ins += ['-i', MUSIC]
    fc.append(f'[{len(parts)}:a]atrim=0:{total:.2f},afade=t=in:d=0.4,afade=t=out:st={total - 1.6:.2f}:d=1.6,loudnorm=I=-16:TP=-1.5[a]')
    run(['ffmpeg', '-v', 'error', '-y'] + ins + ['-filter_complex', ';'.join(fc), '-map', prev, '-map', '[a]',
         '-c:v', 'libx264', '-preset', 'slow', '-crf', '21', '-pix_fmt', 'yuv420p', '-r', '30', '-c:a', 'aac', '-b:a', '128k',
         '-map_metadata', '-1', '-movflags', '+faststart', '-t', f'{total:.2f}', out])
    run(['ffmpeg', '-v', 'error', '-y', '-ss', '1.4', '-i', os.path.join(tmp, 'intro.mp4'), '-frames:v', '1', out[:-4] + '-cover.jpg'])
    print(out, f'{total:.1f}s')


if __name__ == '__main__':
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    main(*sys.argv[1:])
