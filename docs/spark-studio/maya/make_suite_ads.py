"""Build the Maya Business suite ads: one tall (1080x1920) and one wide (1920x1080) per talking clip.

Usage: python3 make_suite_ads.py WORKDIR
WORKDIR holds clips/NN.mp4 (Maya talking, 720x1280) and gets out/tall-NN.mp4, out/wide-NN.mp4.
Captions come from the clip's own audio (faster_whisper word times) so they always match what she says.
Studio picture: studio/img/business-suite.jpg. No prices, no supplier names.
"""
import json, os, re, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W = sys.argv[1]
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
SUITE = os.path.join(REPO, 'studio/img/business-suite.jpg')
F_XB = '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'
F_B = '/usr/share/fonts/opentype/inter/Inter-Bold.otf'
F_SB = '/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'
INK, BLUE, GREEN, PURPLE = (17, 24, 39), (59, 91, 255), (22, 163, 74), (124, 92, 255)
END = 3.2  # seconds of end card

HEAD = {
 '01': 'One form. Everything matches.', '02': 'Your card lives on your phone', '03': 'Your letterhead in minutes',
 '04': 'A card that never runs out', '05': 'Checked by a real person', '06': 'No designer needed',
 '07': 'Changed your number?', '08': 'Share your card anywhere', '09': 'Type right on your letterhead',
 '10': "Look like the business you're becoming"}

def font(p, s): return ImageFont.truetype(p, s)

def wrap(d, text, f, maxw):
    lines, cur = [], ''
    for w in text.split():
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=f) <= maxw: cur = t
        else: lines.append(cur); cur = w
    lines.append(cur); return lines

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
    g = Image.new('RGB', img.size)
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

def suite_pic(w):
    s = Image.open(SUITE).convert('RGB'); return s.resize((w, int(s.height * w / s.width)), Image.LANCZOS)

def bottom(d, cx, py, by, bw=540, bh=110, fs=52, af=46, bs=56):
    """The end card's bottom block, always centred on cx (Joseph, 2026-12-29: "Yes always center it"): Try it today button, web address, Spark Studios."""
    d.rounded_rectangle((cx - bw // 2, py, cx + bw // 2, py + bh), bh // 2, fill=GREEN)
    d.text((cx, py + bh // 2), 'Try it today', font=font(F_B, fs), fill='white', anchor='mm')
    d.text((cx, py + bh + 40), 'sparkstudiosai.com', font=font(F_SB, af), fill=INK, anchor='ma')
    tw = d.textlength('Spark Studios', font=font(F_B, bs)); brand(d, cx - (bs * 1.25 + tw) / 2, by, bs)

def end_card(w, h, path):
    img = soft_bg(w, h).convert('RGBA'); d = ImageDraw.Draw(img)
    tall = h > w
    if tall:
        f = font(F_XB, 150); y = 170
        for ln in ['Business', 'suite']: gradient_text(img, (80, y), ln, f); y += 165
        d.text((84, y + 20), 'Digital card · Letterhead · Envelope', font=font(F_SB, 46), fill=(75, 85, 99))
        p = suite_pic(1000); card(img, (40, y + 120, 1040, y + 120 + p.height + 40), 36); img.paste(p, (40 + 0, y + 140))
        py = y + 120 + p.height + 110
        bottom(d, w // 2, py, h - 130)
    else:
        p = suite_pic(1000); card(img, (860, 120, 1880, 120 + p.height + 40), 36); img.paste(p, (870, 140))
        f = font(F_XB, 130); y = 150
        for ln in ['Business', 'suite']: gradient_text(img, (90, y), ln, f); y += 145
        d.text((94, y + 20), 'Digital card · Letterhead', font=font(F_SB, 44), fill=(75, 85, 99))
        d.text((94, y + 75), '· Envelope', font=font(F_SB, 44), fill=(75, 85, 99))
        py = y + 190
        bottom(d, 455, py, h - 120, bw=470, bh=100, fs=48, af=44, bs=52)   # centred under the words on the left
    img.convert('RGB').save(path, quality=95)

def head_png(text, w, path, size):
    img = Image.new('RGBA', (w, 400), (0, 0, 0, 0)); d = ImageDraw.Draw(img); f = font(F_XB, size)
    lines = wrap(d, text, f, w - 120); lh = int(size * 1.15); hgt = lh * len(lines) + 60
    card(img, (30, 20, w - 30, 20 + hgt), 30)
    y = 50
    for ln in lines: gradient_text(img, (70, y), ln, f, BLUE, PURPLE); y += lh
    img.crop((0, 0, w, 20 + hgt + 40)).save(path)

def cap_png(text, w, path, size):
    img = Image.new('RGBA', (w, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(img); f = font(F_XB, size)
    lines = wrap(d, text, f, w - 100); lh = int(size * 1.2)
    y = 20
    for ln in lines:
        d.text((w // 2, y), ln, font=f, fill='white', anchor='ma', stroke_width=max(4, size // 11), stroke_fill=(0, 0, 0))
        y += lh
    img.crop((0, 0, w, y + 30)).save(path)

def words_of(clip):
    from faster_whisper import WhisperModel
    global _M
    if '_M' not in globals(): _M = WhisperModel('small', compute_type='int8')
    a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', clip, '-ar', '16000', '-ac', '1', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
    segs, _ = _M.transcribe(a, language='en', word_timestamps=True)
    return [(w.start, w.end, w.word.strip()) for s in segs for w in s.words]

def chunks(words):
    # whole phrases: break at punctuation or a real pause; split long phrases in two halves
    phr, cur = [], []
    for i, (s, e, t) in enumerate(words):
        cur.append((s, e, t))
        nxt = words[i + 1][0] if i + 1 < len(words) else None
        if t[-1:] in '.?!,' or nxt is None or nxt - e > 0.45: phr.append(cur); cur = []
    merged = []
    for p in phr:
        if merged and len(merged[-1]) <= 2 and merged[-1][-1][2][-1:] not in '.?!': merged[-1] = merged[-1] + p
        else: merged.append(p)
    phr = merged
    out = []
    for p in phr:
        parts = [p] if len(p) <= 6 else [p[:(len(p) + 1) // 2], p[(len(p) + 1) // 2:]]
        for q in parts: out.append((q[0][0], q[-1][1], ' '.join(x[2] for x in q)))
    # show each chunk until the next one starts (no flicker)
    res = []
    for i, (s, e, t) in enumerate(out):
        nx = out[i + 1][0] if i + 1 < len(out) else e + 0.4
        res.append((s, min(nx, e + 0.6), t))
    return res

def dur(p): return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout)

def build(n):
    clip = f'{W}/clips/{n}.mp4'; t = f'{W}/tmp/{n}'; os.makedirs(t, exist_ok=True); os.makedirs(f'{W}/out', exist_ok=True)
    ws = words_of(clip)
    # captions use the exact script words (punctuation, capitals) timed to her mouth; a clip whose words differ is refused
    script = []
    for w in json.load(open(f'{W}/lines.json'))[n].split():  # "print-ready" is spoken as two words: show it once
        parts = w.split('-'); script += [w] + [''] * (len(parts) - 1)
    norm = lambda x: re.sub(r'[^a-z0-9]', '', x.lower())
    said = [norm(w[2]) for w in ws]
    import difflib
    flat = [norm(p) for w in script if w for p in w.split('-')]
    if difflib.SequenceMatcher(None, said, flat).ratio() < 0.9:
        print(n, 'WORDS DO NOT MATCH THE SCRIPT, not built:', ' '.join(w[2] for w in ws)); return
    if len(ws) == len(script):
        out = []
        for (s0, e0, _), word in zip(ws, script):
            if word: out.append((s0, e0, word))
            else: out[-1] = (out[-1][0], e0, out[-1][2])  # second half of a hyphenated word
        ws = out
    else: print(n, 'note: word count differs, captions use the spoken words')
    cs = chunks(ws)
    cs = [(s0, e0, x[:1].upper() + x[1:]) if i == 0 or cs[i - 1][2][-1:] in '.?!' else (s0, e0, x) for i, (s0, e0, x) in enumerate(cs)]
    D = min(dur(clip), ws[-1][1] + 0.7)  # cut the quiet tail after her last word
    json.dump({'words': ws, 'chunks': cs}, open(f'{t}/words.json', 'w'))
    for kind, (w, h) in [('tall', (1080, 1920)), ('wide', (1920, 1080))]:
        end_card(w, h, f'{t}/end-{kind}.jpg')
        if kind == 'tall':
            head_png(HEAD[n], 1080, f'{t}/head-tall.png', 76); hx, hy = 0, 90
            capw, caps, cx, cy = 1000, 74, 40, 1330
            base = f"[0:v]scale=1080:1920,setsar=1,fps=30[b0]"
        else:
            head_png(HEAD[n], 1040, f'{t}/head-wide.png', 62); hx, hy = 810, 50
            capw, caps, cx, cy = 640, 50, 0, 760
            pic = suite_pic(880); bgw = soft_bg(1920, 1080).convert('RGBA'); card(bgw, (880, 250, 1780, 250 + pic.height + 20), 30)
            bgw.paste(pic, (890, 260)); brand(ImageDraw.Draw(bgw), 890, 1080 - 105, 46); bgw.convert('RGB').save(f'{t}/bg-wide.jpg', quality=95)
            base = f"[2:v]scale=1920:1080,setsar=1,fps=30[bg];[0:v]scale=608:1080,setsar=1,fps=30[m];[bg][m]overlay=40:0[b0]"
        inputs = ['-i', clip, '-loop', '1', '-t', str(END), '-i', f'{t}/end-{kind}.jpg']
        if kind == 'wide': inputs += ['-loop', '1', '-t', str(D), '-i', f'{t}/bg-wide.jpg']
        inputs += ['-i', f'{t}/head-{kind}.png']
        hi = len([x for x in inputs if x == '-i']) - 1
        fc = [base, f"[b0][{hi}:v]overlay={hx}:{hy}[b1]"]; last = 'b1'
        for i, (s, e, txt) in enumerate(cs):
            p = f'{t}/cap-{kind}-{i:02d}.png'; cap_png(txt, capw, p, caps)
            inputs += ['-i', p]; idx = hi + 1 + i
            fc.append(f"[{last}][{idx}:v]overlay={cx}:{cy}:enable='between(t,{s:.2f},{e:.2f})'[c{i}]"); last = f'c{i}'
        fc.append(f"[1:v]scale={w}:{h},setsar=1,fps=30,format=yuv420p[e]")
        fc.append(f"[{last}]format=yuv420p,trim=0:{D:.3f},setpts=PTS-STARTPTS[mv]")
        fc.append(f"[mv][e]xfade=transition=fade:duration=0.4:offset={D - 0.4:.3f}[v]")
        fc.append(f"[0:a]apad=pad_dur={END},atrim=0:{D + END - 0.4:.3f},afade=t=out:st={D - 0.3:.3f}:d=0.3[a]")
        out = f'{W}/out/{kind}-{n}.mp4'
        r = subprocess.run(['ffmpeg', '-v', 'error', '-y', *inputs, '-filter_complex', ';'.join(fc), '-map', '[v]', '-map', '[a]',
                            '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k',
                            '-movflags', '+faststart', out], capture_output=True, text=True)
        print(n, kind, 'ok' if r.returncode == 0 else r.stderr[-600:], f'{dur(out):.1f}s' if r.returncode == 0 else '')
    print(n, '|', ' / '.join(c[2] for c in cs))

if __name__ == '__main__':
    for n in (sys.argv[2:] or sorted(f[:2] for f in os.listdir(f'{W}/clips'))): build(n)
