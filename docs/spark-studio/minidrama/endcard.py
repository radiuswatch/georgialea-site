"""Joseph picked the Photo fix ad's ending (2026-12-25): render minidrama/end-drama.html (same look, drama words) and pass it
with --card. Add the Spark Studios end card to a finished drama episode: the same card as Maya's ads (Joseph, 2026-12-25:
"Use the same look and information as the ads"). --own draws a drama-specific card instead.

Usage: python3 endcard.py EPISODE.mp4 OUT.mp4 --after SECONDS [--pic STILL.jpg] [--hold 4]
--after is when the last spoken word ends (the fade starts just after it).
Joseph, 2026-12-25: "The outro should fade with spark studios information there that we created for the ads after maya finished her lines".
"""
import argparse, os, subprocess, tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

F_XB = '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'
F_B = '/usr/share/fonts/opentype/inter/Inter-Bold.otf'
F_SB = '/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'
INK, BLUE, GREEN, PURPLE = (17, 24, 39), (59, 91, 255), (22, 163, 74), (124, 92, 255)

def font(p, s): return ImageFont.truetype(p, s)

def star(d, cx, cy, r, fill):
    k = r * 0.28
    d.polygon([(cx, cy - r), (cx + k, cy - k), (cx + r, cy), (cx + k, cy + k), (cx, cy + r), (cx - k, cy + k), (cx - r, cy), (cx - k, cy - k)], fill=fill)

def brand(d, x, y, s):
    star(d, x + s * 0.5, y + s * 0.55, s * 0.5, PURPLE)
    d.text((x + s * 1.25, y), 'Spark Studios', font=font(F_B, s), fill=INK)

def gradient_text(img, xy, text, f, c1=BLUE, c2=GREEN):
    m = Image.new('L', img.size, 0); ImageDraw.Draw(m).text(xy, text, font=f, fill=255)
    bb = m.getbbox()
    if not bb: return
    a = np.linspace(0, 1, max(1, bb[2] - bb[0]))
    row = np.array([[int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3)] for t in a], np.uint8)
    arr = np.zeros((img.size[1], img.size[0], 3), np.uint8); arr[:, bb[0]:bb[2]] = row
    img.paste(Image.fromarray(arr), (0, 0), m)

def soft_bg(w, h):
    y = np.linspace(0, 1, h)[:, None]; x = np.linspace(0, 1, w)[None, :]
    base = np.ones((h, w, 3)) * 255
    base[..., 0] -= 14 * y + 10 * x; base[..., 1] -= 10 * y; base[..., 2] -= 2 * y
    return Image.fromarray(base.clip(0, 255).astype(np.uint8))

def card(img, box, r=28, fill=(255, 255, 255, 235)):
    o = Image.new('RGBA', img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(o)
    sh = Image.new('RGBA', img.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((box[0], box[1] + 10, box[2], box[3] + 10), r, fill=(0, 0, 0, 60))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18))); d.rounded_rectangle(box, r, fill=fill); img.alpha_composite(o)

def bottom(d, cx, py, by, bw=540, bh=110, fs=52, af=46, bs=56):
    """The end card's bottom block, always centred on cx (Joseph, 2026-12-29: "Yes always center it"): Try it today button, web address, Spark Studios."""
    d.rounded_rectangle((cx - bw // 2, py, cx + bw // 2, py + bh), bh // 2, fill=GREEN)
    d.text((cx, py + bh // 2), 'Try it today', font=font(F_B, fs), fill='white', anchor='mm')
    d.text((cx, py + bh + 40), 'sparkstudiosai.com', font=font(F_SB, af), fill=INK, anchor='ma')
    tw = d.textlength('Spark Studios', font=font(F_B, bs)); brand(d, cx - (bs * 1.25 + tw) / 2, by, bs)

def end_card(pic, path, w=1080, h=1920):
    img = soft_bg(w, h).convert('RGBA'); d = ImageDraw.Draw(img)
    f = font(F_XB, 140); y = 150
    for ln in ['Created in', 'Spark Studios']: gradient_text(img, (80, y), ln, f); y += 155
    d.text((84, y + 20), 'Actors · Voices · Scenes · Music', font=font(F_SB, 46), fill=(75, 85, 99))
    if pic:
        s = Image.open(pic).convert('RGB'); pw = 470; ph = int(pw * 16 / 9)
        r = max(pw / s.width, ph / s.height); s = s.resize((int(s.width * r) + 1, int(s.height * r) + 1), Image.LANCZOS)
        s = s.crop(((s.width - pw) // 2, (s.height - ph) // 2, (s.width - pw) // 2 + pw, (s.height - ph) // 2 + ph))
        px, py = (w - pw) // 2, y + 110
        card(img, (px - 20, py - 20, px + pw + 20, py + ph + 20), 36)
        m = Image.new('L', (pw, ph), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, pw, ph), 24, fill=255)
        img.paste(s, (px, py), m); y = py + ph + 20
    py = y + 80
    bottom(d, w // 2, py, h - 130)
    img.convert('RGB').save(path, quality=95)

def ad_end_card(path, w=1080, h=1920):
    """The exact end card from Maya's ads (docs/spark-studio/maya/make_suite_ads.py), drawn by that file's own code."""
    import ast
    src = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'maya', 'make_suite_ads.py')
    tree = ast.parse(open(src).read())
    keep = [n for n in tree.body if isinstance(n, (ast.Import, ast.ImportFrom, ast.FunctionDef))
            or (isinstance(n, ast.Assign) and all(isinstance(t, (ast.Name, ast.Tuple)) for t in n.targets)
                and not any(isinstance(x, ast.Name) and x.id == 'W' for t in n.targets for x in ast.walk(t))
                and 'argv' not in ast.unparse(n.value))]
    g = {'__file__': src}
    exec(compile(ast.Module(body=keep, type_ignores=[]), src, 'exec'), g)
    g['end_card'](w, h, path)

def probe(p, what):
    return subprocess.run(['ffprobe', '-v', 'error', '-select_streams', what[0], '-show_entries', what[1], '-of', 'csv=p=0', p], capture_output=True, text=True).stdout.strip()

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('out')
    ap.add_argument('--after', type=float, required=True); ap.add_argument('--pic'); ap.add_argument('--hold', type=float, default=4.0); ap.add_argument('--card', help='a ready 1080x1920 end card picture (e.g. end-drama.html rendered); used as is'); ap.add_argument('--own', action='store_true', help='drama card instead of the ad card')
    a = ap.parse_args()
    w, h = probe(a.src, ('v', 'stream=width,height')).split(',')[:2]
    t = tempfile.mkdtemp(); jpg = os.path.join(t, 'end.jpg')
    if a.card: jpg = a.card
    elif a.own: end_card(a.pic, jpg)
    else: ad_end_card(jpg)
    D = a.after + 0.35; X = 0.8  # keep a breath after her last word, then an 0.8 s fade
    fc = (f"[0:v]tpad=stop_mode=clone:stop_duration=3,trim=0:{D + X:.3f},setpts=PTS-STARTPTS,fps=30,format=yuv420p[mv];"
          f"[1:v]scale={w}:{h},setsar=1,fps=30,format=yuv420p[e];"
          f"[mv][e]xfade=transition=fade:duration={X}:offset={D:.3f}[v];"
          f"[0:a]apad=pad_dur={a.hold + X},atrim=0:{D + a.hold:.3f},afade=t=out:st={D - 0.1:.3f}:d={a.hold:.2f}[a]")
    r = subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', a.src, '-loop', '1', '-t', str(a.hold + X + 1), '-i', jpg,
                        '-filter_complex', fc, '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-preset', 'medium', '-crf', '19',
                        '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', a.out], capture_output=True, text=True)
    print('ok' if r.returncode == 0 else r.stderr[-800:], probe(a.out, ('v', 'format=duration')) if r.returncode == 0 else '')
