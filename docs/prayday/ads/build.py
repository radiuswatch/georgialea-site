#!/usr/bin/env python3
"""Pray Day Bible voiceover ads (Joseph, 2026-12-29: 3 ads, "free with all the features of the top paid apps").

  python3 build.py SRC_DIR OUT_DIR [ad1 ad2 ad3]

SRC_DIR holds vo1-3.mp3, music.mp3, s1..s9.mp4 (Kling 3 Pro tall shots), big1-4.png (App Store screenshots), icon.png
and words.json (word timings from faster-whisper: {"vo1": [[start, end, word], ...]}).
The spoken call to action is replaced by cta.mp3 over the end card. Pauses longer than MAX_GAP are shortened so the ad keeps moving; each picture starts on its sentence; the call to action
is spoken over the end card; the end card bottom is centred (rule 21); sound ends at about -16 LUFS (rule 22).
"""
import json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS, SR = 1080, 1920, 30, 48000
MAX_GAP, NEW_GAP = 0.85, 0.6
F_XB = '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'
F_B = '/usr/share/fonts/opentype/inter/Inter-Bold.otf'
F_SB = '/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'
PURPLE_D, PURPLE_L, GOLD = (52, 20, 78), (112, 46, 142), (242, 196, 86)

# visuals: (source, sentence index, fraction into that sentence). 'END' = end card from there on.
ADS = {
    'ad1': ('vo1', [('s1', 0, 0), ('big1', 2, 0), ('big2', 3, 0), ('s3', 4, 0), ('s2', 5, 0), ('s5', 8, 0), ('END', 9, 0)]),
    'ad2': ('vo2', [('s1', 0, 0), ('s9', 1, 0), ('s4', 2, 0), ('big1', 3, 0), ('s5', 4, 0), ('END', 5, 0)]),
    'ad3': ('vo3', [('s6', 0, 0), ('big2', 1, 0), ('big3', 2, 0), ('s7', 2, 0.42), ('big4', 2, 0.75), ('s8', 3, 0), ('END', 4, 0)]),
}
# Each App Store screenshot floats as a card over a soft moving shot (never a still frame: Joseph, 2026-12-29, "stop in the
# middle"), at most CARD_MAX seconds, then the shot itself plays. No zoom on the phone screen (rule 16).
BG = {'ad1': {'big1': 's9', 'big2': 's3'}, 'ad2': {'big1': 's2'}, 'ad3': {'big2': 's6', 'big3': 's7', 'big4': 's7'}}
CARD_MAX = 3.2
FIX = [('Prayday', 'Pray Day'), ('Pray day', 'Pray Day'), ('signup', 'sign up'), ('Bible Everything', 'Bible. Everything')]


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode: sys.exit('FAILED: ' + ' '.join(cmd)[:300] + '\n' + r.stderr[-1500:])


def font(p, s): return ImageFont.truetype(p, s)


def load_audio(p):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def tighten(words, audio):
    """Cut pauses longer than MAX_GAP down to NEW_GAP. Returns new audio and a function old time -> new time."""
    keep, cuts = [], []  # cuts: (old_start, removed_seconds)
    pos = 0.0
    for a, b in zip(words, words[1:]):
        gap = b[0] - a[1]
        if gap > MAX_GAP:
            cs, ce = a[1] + NEW_GAP / 2, b[0] - NEW_GAP / 2
            keep.append((pos, cs)); cuts.append((cs, ce - cs)); pos = ce
    keep.append((pos, len(audio) / SR))
    out, fade = [], int(0.012 * SR)
    for s, e in keep:
        seg = audio[int(s * SR):int(e * SR)].copy()
        if len(seg) > 2 * fade:
            seg[:fade] *= np.linspace(0, 1, fade); seg[-fade:] *= np.linspace(1, 0, fade)
        out.append(seg)

    def remap(t):
        return t - sum(r for cs, r in cuts if cs < t)
    return np.concatenate(out), remap


def sentences(words):
    sent, cur = [], []
    for w in words:
        cur.append(w)
        if w[2].endswith(('.', '?', '!')):
            sent.append(cur); cur = []
    if cur: sent.append(cur)
    res = []
    for s in sent:
        txt = ' '.join(x[2] for x in s)
        for a, b in FIX: txt = txt.replace(a, b)
        res.append((s[0][0], s[-1][1], txt, s))
    return res


def caption_png(text, path):
    """White words on a dark rounded box, readable over pictures and app screenshots alike."""
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img); f = font(F_XB, 58)
    lines, cur = [], ''
    for w in text.split():
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=f) > W - 220 and cur: lines.append(cur); cur = w
        else: cur = t
    lines.append(cur)
    lh = 76; top = 1470 - len(lines) * lh // 2
    bw = max(d.textlength(ln, font=f) for ln in lines) + 70
    d.rounded_rectangle((W // 2 - bw / 2, top - 22, W // 2 + bw / 2, top + len(lines) * lh + 10), 30, fill=(22, 10, 34, 205))
    for i, ln in enumerate(lines):
        d.text((W // 2, top + i * lh + lh // 2 - 6), ln, font=f, fill='white', anchor='mm')
    img.save(path)


def chunks(sent):
    """Split a sentence into caption pieces of about 6 words, timed by the words."""
    s0, s1, txt, ws = sent
    words = txt.split()
    if len(words) <= 7: return [(s0, s1, txt)]
    n = (len(words) + 5) // 6; per = len(words) / n; out = []
    for i in range(n):
        a, b = int(round(i * per)), int(round((i + 1) * per))
        ta = ws[min(int(a * len(ws) / len(words)), len(ws) - 1)][0]
        tb = ws[min(int(b * len(ws) / len(words)) - 1, len(ws) - 1)][1]
        out.append((ta, tb, ' '.join(words[a:b])))
    return out


def gradient(w, h):
    y = np.linspace(0, 1, h)[:, None, None]
    c = np.array(PURPLE_D) * (1 - y) + np.array(PURPLE_L) * y
    return Image.fromarray(np.repeat(c, w, axis=1).astype(np.uint8))


def end_card(src, path):
    img = gradient(W, H).convert('RGBA'); d = ImageDraw.Draw(img); cx = W // 2
    ic = Image.open(os.path.join(src, 'icon.png')).convert('RGBA').resize((380, 380))
    m = Image.new('L', ic.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, 379, 379), 84, fill=255)
    sh = Image.new('RGBA', img.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((cx - 190, 300, cx + 190, 680), 84, fill=(0, 0, 0, 110))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(24))); img.paste(ic, (cx - 190, 280), m)
    d.text((cx, 790), 'Pray Day Bible', font=font(F_XB, 112), fill='white', anchor='mm')
    d.text((cx, 905), "It shouldn't cost anything", font=font(F_B, 60), fill=(240, 230, 248), anchor='mm')
    d.text((cx, 980), "to read God's Word.", font=font(F_B, 60), fill=GOLD, anchor='mm')
    for i, t in enumerate(['No ads  ·  No tracking  ·  No sign up']):
        d.text((cx, 1090 + i * 60), t, font=font(F_SB, 44), fill=(220, 205, 235), anchor='mm')
    bw, bh, py = 600, 124, 1330  # centred bottom block (rule 21)
    d.rounded_rectangle((cx - bw // 2, py, cx + bw // 2, py + bh), bh // 2, fill=GOLD)
    d.text((cx, py + bh // 2), 'Download free', font=font(F_XB, 58), fill=PURPLE_D, anchor='mm')
    d.text((cx, py + bh + 70), 'Free on the App Store', font=font(F_B, 52), fill='white', anchor='mm')
    d.text((cx, py + bh + 140), 'Search: Pray Day Bible', font=font(F_SB, 46), fill=(235, 222, 245), anchor='mm')
    img.convert('RGB').save(path)


def still_frame(png, path):
    im = Image.open(png).convert('RGB'); bg = im.getpixel((8, 8))
    im = im.resize((int(im.width * H / im.height), H), Image.LANCZOS)
    c = Image.new('RGB', (W, H), bg); c.paste(im, ((W - im.width) // 2, 0)); c.save(path)


def segment(src, vis, dur, out, tmp, bg=None):
    if vis.startswith('s'):
        p = os.path.join(src, vis + '.mp4')
        clip = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p],
                                    capture_output=True, text=True).stdout)
        k = min(max(dur / clip, 1.0), 1.4)  # slow up to 1.4x, then hold the last frame
        vf = f'setpts={k:.4f}*PTS,scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},tpad=stop_mode=clone:stop_duration=10'
        run(['ffmpeg', '-v', 'error', '-y', '-i', p, '-vf', vf, '-t', f'{dur:.3f}', '-an', '-c:v', 'libx264', '-preset', 'medium',
             '-crf', '18', '-pix_fmt', 'yuv420p', out])
    elif vis == 'END':
        jpg = os.path.join(tmp, 'end.jpg'); end_card(src, jpg)
        vf = f"scale=w='2*trunc({W}*(1+0.035*t/{dur:.3f})/2)':h=-2:eval=frame,crop={W}:{H},fps={FPS},format=yuv420p"
        run(['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-framerate', str(FPS), '-i', jpg, '-t', f'{dur:.3f}', '-vf', vf,
             '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', out])
    else:
        card = os.path.join(tmp, vis + '_card.png'); card_png(os.path.join(src, vis + '.png'), card)
        p = os.path.join(src, bg + '.mp4'); show = dur if dur <= CARD_MAX + 0.4 else CARD_MAX
        clip = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p],
                                    capture_output=True, text=True).stdout)
        k = max(1.15, min(dur / clip + 0.03, 1.45))  # long enough that the shot never stops
        fc = (f'[0:v]setpts={k:.4f}*PTS,scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},'
              f'tpad=stop_mode=clone:stop_duration=10,split[a][b];[a]boxblur=28:2,eq=brightness=-0.10[bl];'
              f"[bl][1:v]overlay=0:'150-46*t/{show:.3f}'[c];[b][c]overlay=0:0:enable='lt(t,{show:.3f})',format=yuv420p[v]")
        run(['ffmpeg', '-v', 'error', '-y', '-i', p, '-loop', '1', '-framerate', str(FPS), '-i', card, '-filter_complex', fc,
             '-map', '[v]', '-t', f'{dur:.3f}', '-an', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', out])


def card_png(png, path):
    im = Image.open(png).convert('RGB'); ch = 1560; cw = int(im.width * ch / im.height)
    im = im.resize((cw, ch), Image.LANCZOS)
    c = Image.new('RGBA', (W, ch + 120), (0, 0, 0, 0)); x = (W - cw) // 2
    sh = Image.new('RGBA', c.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((x, 40, x + cw, 40 + ch), 44, fill=(0, 0, 0, 150))
    c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(26)))
    m = Image.new('L', (cw, ch), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, cw - 1, ch - 1), 44, fill=255)
    c.paste(im, (x, 20), m); c.save(path)


def build(name, src, outdir):
    vo, plan = ADS[name]
    tmp = os.path.join(outdir, 'tmp_' + name); os.makedirs(tmp, exist_ok=True)
    words = json.load(open(os.path.join(src, 'words.json')))[vo]
    audio, remap = tighten(words, load_audio(os.path.join(src, vo + '.mp3')))
    sents = [(remap(a), remap(b), t, [(remap(x[0]), remap(x[1]), x[2]) for x in ws]) for a, b, t, ws in sentences(words)]
    starts = []
    for vis, si, fr in plan:
        a, b = sents[si][0], sents[si][1]
        starts.append(0.0 if not starts else a + fr * (b - a) - (0.15 if fr == 0 else 0))
    end_at = starts[-1]
    # Joseph, 2026-12-29: over the end card she says "It shouldn't cost anything to read God's Word." (cta.mp3)
    cta = load_audio(os.path.join(src, 'cta.mp3'))  # trimmed to the spoken words
    cut = int(sents[plan[-1][1]][0] * SR) - int(0.05 * SR)
    pad = np.zeros(int(0.35 * SR), np.float32)
    audio = np.concatenate([audio[:cut], pad, cta])
    total = len(audio) / SR + 1.4
    np.clip(audio, -1, 1).astype(np.float32).tofile(os.path.join(tmp, 'vo.f32'))
    # pictures
    parts = []
    for i, (vis, _, _) in enumerate(plan):
        a = starts[i]; b = starts[i + 1] if i + 1 < len(plan) else total
        seg = os.path.join(tmp, f'p{i:02d}.mp4'); segment(src, vis, b - a, seg, tmp, BG[name].get(vis)); parts.append(seg)
    with open(os.path.join(tmp, 'list.txt'), 'w') as f:
        for p in parts: f.write(f"file '{p}'\n")
    run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', os.path.join(tmp, 'list.txt'), '-c', 'copy', os.path.join(tmp, 'pics.mp4')])
    # captions (not over the end card: it says the same thing)
    caps = [c for s in sents for c in chunks(s) if c[0] < end_at - 0.05]
    inputs, chain, last = [], [], '[0:v]'
    for i, (a, b, t) in enumerate(caps):
        png = os.path.join(tmp, f'c{i:02d}.png'); caption_png(t, png); inputs += ['-i', png]
        nxt = caps[i + 1][0] if i + 1 < len(caps) else end_at
        b = min(max(b + 0.25, a + 0.8), nxt, end_at)
        chain.append(f"{last}[{i + 1}:v]overlay=0:0:enable='between(t,{a:.3f},{b:.3f})'[v{i}]"); last = f'[v{i}]'
    # sound: voice + quiet music, faded, then about -16 LUFS
    ai = len(caps) + 1
    fc = ';'.join(chain) + (';' if chain else '') + (
        f"[{ai}:a]aformat=channel_layouts=stereo[vo];"
        f"[{ai + 1}:a]volume=0.16,afade=t=in:d=1.0,afade=t=out:st={total - 1.6:.3f}:d=1.6,atrim=0:{total:.3f}[mu];"
        f"[vo][mu]amix=inputs=2:duration=longest:normalize=0,atrim=0:{total:.3f},loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000[a]")
    out = os.path.join(outdir, f'prayday-{name}.mp4')
    run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(tmp, 'pics.mp4')] + inputs +
        ['-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', os.path.join(tmp, 'vo.f32'), '-i', os.path.join(src, 'music.mp3'),
         '-filter_complex', fc, '-map', last if chain else '0:v', '-map', '[a]', '-t', f'{total:.3f}',
         '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', out])
    print(f'{out}  {total:.1f}s  end card at {end_at:.1f}s')
    return out


if __name__ == '__main__':
    src, outdir = sys.argv[1], sys.argv[2]; os.makedirs(outdir, exist_ok=True)
    for n in (sys.argv[3:] or list(ADS)): build(n, src, outdir)
