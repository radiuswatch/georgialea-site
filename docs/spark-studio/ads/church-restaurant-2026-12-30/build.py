#!/usr/bin/env python3
"""Church and restaurant sample ads (Joseph, 2026-12-30: "Yes 2 church 1 restaurant ads"; restaurant shows Mexican, Italian,
barbecue and seafood). Tall voiceover ads from Spark Studios pieces: voice Evie, one music bed, Kling 3 Pro shots.

  python3 build.py SRC_DIR OUT_DIR [church1 church2 restaurant]

SRC_DIR holds vo1-3.mp3, music.mp3 and the shots <name>.mp4. Word timings come from faster-whisper (words.json is cached).
Long pauses are shortened, each shot starts on its sentence, the last sentence (the call to action) is spoken over the end
card (rule 16), the end card bottom is centred (rule 21) with the web address (rule 15), sound ends at about -16 LUFS (rule 22).
"""
import json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS, SR = 1080, 1920, 30, 48000
MAX_GAP, NEW_GAP, MAX_SLOW = 0.85, 0.6, 1.4
F_XB = '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'
F_B = '/usr/share/fonts/opentype/inter/Inter-Bold.otf'
F_SB = '/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'

# shots: (shot, sentence index, fraction into that sentence, or a word to start on); 'END' = end card from there on (the spoken call to action).
ADS = {
    'church1': dict(vo='vo1', shots=[('c1a', 0, 0), ('c1b', 1, 0), ('c2b', 2, 0), ('c1c', 3, 0), ('END', 4, 0)],
                    top=(14, 24, 52), bot=(38, 58, 108), accent=(242, 196, 86), ink=(14, 24, 52),
                    head=['Church videos,', 'every week'], sub='Services  ·  Events  ·  Sermons',
                    extra='Posted on Facebook, Instagram, TikTok and YouTube',
                    button='Get 3 free samples', site='sparkstudiosai.com', name='Spark Studios'),
    'church2': dict(vo='vo2', shots=[('c2a', 0, 0), ('c2web', 1, 0), ('c2give', 1, 'giving'), ('c2serm', 1, 'sermons'),
                                     ('c2evt', 1, 'events'), ('c2app', 1, 'own'), ('c2fam', 2, 0), ('c2c', 3, 0), ('END', 4, 0)],
                    top=(14, 24, 52), bot=(38, 58, 108), accent=(242, 196, 86), ink=(14, 24, 52),
                    head=['Your church website', 'and app'], sub='Online giving  ·  Sermons  ·  Events',
                    extra='Church websites from $999.99',
                    button='Get started', site='appplanetusa.com', name='App Planet USA'),
    'restaurant': dict(vo='vo3', shots=[('r1', 0, 0), ('rmex', 2, 0), ('rita', 2, 0.55), ('rbbq', 3, 0), ('rsea', 3, 0.5),
                                        ('r5', 4, 0), ('END', 5, 0)],
                       top=(44, 14, 10), bot=(120, 36, 20), accent=(255, 176, 59), ink=(44, 14, 10),
                       head=['More full tables,', 'every night'], sub='Mexican  ·  Italian  ·  Barbecue  ·  Seafood',
                       extra='Food videos and ads, posted for you every week',
                       button='Get 3 free samples', site='sparkstudiosai.com', name='Spark Studios'),
}
FIX = [('add pictures', 'ad pictures'), ('You cook, we', 'You cook. We'), ('week nights', 'weeknights'), ('Tiktok', 'TikTok'), ('Youtube', 'YouTube')]


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode: sys.exit('FAILED: ' + ' '.join(cmd)[:300] + '\n' + r.stderr[-1500:])


def font(p, s): return ImageFont.truetype(p, s)


def dur_of(p):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p],
                                capture_output=True, text=True).stdout)


def load_audio(p):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def word_times(src):
    cache = os.path.join(src, 'words.json')
    if os.path.exists(cache): return json.load(open(cache))
    from faster_whisper import WhisperModel
    m = WhisperModel('small.en', compute_type='int8'); out = {}
    for vo in ('vo1', 'vo2', 'vo3'):
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(src, vo + '.mp3'), '-f', 'f32le', '-ac', '1', '-ar', '16000', '-'],
                             capture_output=True).stdout
        segs, _ = m.transcribe(np.frombuffer(raw, np.float32).copy(), word_timestamps=True, language='en')
        out[vo] = [[w.start, w.end, w.word.strip()] for s in segs for w in s.words]
    json.dump(out, open(cache, 'w')); return out


def tighten(words, audio):
    keep, cuts, pos = [], [], 0.0
    for a, b in zip(words, words[1:]):
        if b[0] - a[1] > MAX_GAP:
            cs, ce = a[1] + NEW_GAP / 2, b[0] - NEW_GAP / 2
            keep.append((pos, cs)); cuts.append((cs, ce - cs)); pos = ce
    keep.append((pos, len(audio) / SR))
    out, fade = [], int(0.012 * SR)
    for s, e in keep:
        seg = audio[int(s * SR):int(e * SR)].copy()
        if len(seg) > 2 * fade: seg[:fade] *= np.linspace(0, 1, fade); seg[-fade:] *= np.linspace(1, 0, fade)
        out.append(seg)
    return np.concatenate(out), (lambda t: t - sum(r for cs, r in cuts if cs < t))


def sentences(words):
    sent, cur = [], []
    for w in words:
        cur.append(w)
        if w[2].endswith(('.', '?', '!')): sent.append(cur); cur = []
    if cur: sent.append(cur)
    res = []
    for s in sent:
        txt = ' '.join(x[2] for x in s)
        for a, b in FIX: txt = txt.replace(a, b)
        res.append((s[0][0], s[-1][1], txt, s))
    return res


def chunks(sent):
    s0, s1, txt, ws = sent; words = txt.split()
    if len(words) <= 7: return [(s0, s1, txt)]
    n = (len(words) + 5) // 6; per = len(words) / n; out = []
    cuts = [int(round(i * per)) for i in range(n + 1)]
    weak = {'and', 'ad', 'a', 'an', 'the', 'of', 'to', 'for', 'your', 'our', 'with', 'on', 'in', 'so'}
    for j in range(1, n):  # break after a comma, never right after a small joining word
        best = min(range(max(cuts[j - 1] + 2, cuts[j] - 2), min(cuts[j + 1] - 1, cuts[j] + 3)),
                   key=lambda k: abs(k - cuts[j]) + (3 if words[k - 1].lower().strip(',.') in weak else 0)
                   - (2 if words[k - 1].endswith(',') else 0), default=cuts[j])
        cuts[j] = best
    for i in range(n):
        a, b = cuts[i], cuts[i + 1]
        ta = ws[min(int(a * len(ws) / len(words)), len(ws) - 1)][0]
        tb = ws[min(int(b * len(ws) / len(words)) - 1, len(ws) - 1)][1]
        out.append((ta, tb, ' '.join(words[a:b])))
    return out


def caption_png(text, path):
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img); f = font(F_XB, 58)
    lines, cur = [], ''
    for w in text.split():
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=f) > W - 220 and cur: lines.append(cur); cur = w
        else: cur = t
    lines.append(cur)
    lh = 76; top = 1470 - len(lines) * lh // 2
    bw = max(d.textlength(ln, font=f) for ln in lines) + 70
    d.rounded_rectangle((W // 2 - bw / 2, top - 22, W // 2 + bw / 2, top + len(lines) * lh + 10), 30, fill=(12, 12, 18, 205))
    for i, ln in enumerate(lines):
        d.text((W // 2, top + i * lh + lh // 2 - 6), ln, font=f, fill='white', anchor='mm')
    img.save(path)


def end_card(a, path):
    y = np.linspace(0, 1, H)[:, None, None]
    c = np.array(a['top']) * (1 - y) + np.array(a['bot']) * y
    img = Image.fromarray(np.repeat(c, W, axis=1).astype(np.uint8)).convert('RGBA'); d = ImageDraw.Draw(img); cx = W // 2
    yy = 520
    for i, ln in enumerate(a['head']):
        d.text((cx, yy + i * 120), ln, font=font(F_XB, 92), fill='white' if i == 0 else a['accent'], anchor='mm')
    d.text((cx, yy + 290), a['sub'], font=font(F_B, 50), fill=(235, 235, 240), anchor='mm')
    d.text((cx, yy + 380), a['extra'], font=font(F_SB, 40), fill=(215, 215, 225), anchor='mm')
    # centred bottom block (rule 21): button, web address, name
    bw, bh, py = 640, 124, 1250
    d.rounded_rectangle((cx - bw // 2, py, cx + bw // 2, py + bh), bh // 2, fill=a['accent'])
    d.text((cx, py + bh // 2), a['button'], font=font(F_XB, 54), fill=a['ink'], anchor='mm')
    d.text((cx, py + bh + 78), a['site'], font=font(F_B, 60), fill='white', anchor='mm')
    nf = font(F_B, 50); s = 50; tw = d.textlength(a['name'], font=nf)
    x0 = cx - (s * 1.25 + tw) / 2; by = 1560
    if a['name'] == 'Spark Studios':
        sx, sy, r = x0 + s * 0.5, by + s * 0.55, s * 0.5; k = r * 0.28
        d.polygon([(sx, sy - r), (sx + k, sy - k), (sx + r, sy), (sx + k, sy + k), (sx, sy + r), (sx - k, sy + k), (sx - r, sy), (sx - k, sy - k)], fill=a['accent'])
        d.text((x0 + s * 1.25, by), a['name'], font=nf, fill='white')
    else:
        d.text((cx, by + s * 0.55), a['name'], font=nf, fill='white', anchor='mm')
    img.convert('RGB').save(path, quality=95)


def segment(src, vis, dur, out, tmp, a):
    if vis == 'END':
        jpg = os.path.join(tmp, 'end.jpg'); end_card(a, jpg)
        vf = f"scale=w='2*trunc({W}*(1+0.035*t/{dur:.3f})/2)':h=-2:eval=frame,crop={W}:{H},fps={FPS},format=yuv420p"
        run(['ffmpeg', '-v', 'error', '-y', '-loop', '1', '-framerate', str(FPS), '-i', jpg, '-t', f'{dur:.3f}', '-vf', vf,
             '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', out])
        return
    p = os.path.join(src, vis + '.mp4'); clip = dur_of(p)
    k = min(max(dur / clip, 1.0), MAX_SLOW)
    if dur > clip * MAX_SLOW + 0.05: print(f'  WARNING {vis}: {dur:.2f}s is longer than the shot can run without stopping')
    vf = f'setpts={k:.4f}*PTS,scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},tpad=stop_mode=clone:stop_duration=10'
    run(['ffmpeg', '-v', 'error', '-y', '-i', p, '-vf', vf, '-t', f'{dur:.3f}', '-an', '-c:v', 'libx264', '-preset', 'medium',
         '-crf', '18', '-pix_fmt', 'yuv420p', out])


def build(name, src, outdir, words_all):
    a = ADS[name]; tmp = os.path.join(outdir, 'tmp_' + name); os.makedirs(tmp, exist_ok=True)
    words = words_all[a['vo']]
    audio, remap = tighten(words, load_audio(os.path.join(src, a['vo'] + '.mp3')))
    sents = [(remap(s0), remap(s1), t, [(remap(x[0]), remap(x[1]), x[2]) for x in ws]) for s0, s1, t, ws in sentences(words)]
    print(name, [s[2] for s in sents])
    starts = []
    for vis, si, fr in a['shots']:
        s0, s1 = sents[si][0], sents[si][1]
        if isinstance(fr, str):   # start on that spoken word (church2: website, giving, sermons, events, app)
            w = next(x for x in sents[si][3] if fr in x[2].lower()); starts.append(max(0.0, w[0] - 0.12)); continue
        starts.append(0.0 if not starts else s0 + fr * (s1 - s0) - (0.15 if fr == 0 else 0))
    total = len(audio) / SR + 1.4
    ends = starts[1:] + [total]
    parts = []
    for i, ((vis, _, _), s, e) in enumerate(zip(a['shots'], starts, ends)):
        out = os.path.join(tmp, f'p{i:02d}.mp4'); segment(src, vis, e - s, out, tmp, a); parts.append(out)
    lst = os.path.join(tmp, 'list.txt'); open(lst, 'w').write(''.join(f"file '{p}'\n" for p in parts))
    vid = os.path.join(tmp, 'video.mp4')
    run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', vid])
    # captions for every sentence before the end card
    end_at = starts[-1]; caps = []
    for s in sents:
        for c0, c1, txt in chunks(s):
            if c0 >= end_at - 0.05: continue
            png = os.path.join(tmp, f'cap{len(caps):02d}.png'); caption_png(txt, png); caps.append((c0, min(c1 + 0.25, end_at), png))
    for i in range(len(caps) - 1):  # no gaps or overlaps between captions
        caps[i] = (caps[i][0], caps[i + 1][0], caps[i][2])
    inputs = ['-i', vid]; fc = []; last = '0:v'
    for i, (c0, c1, png) in enumerate(caps):
        inputs += ['-loop', '1', '-framerate', str(FPS), '-t', f'{total:.3f}', '-i', png]
        fc.append(f"[{last}][{i + 1}:v]overlay=0:0:enable='gte(t,{c0:.3f})*lt(t,{c1:.3f})'[v{i}]"); last = f'v{i}'
    capvid = os.path.join(tmp, 'captioned.mp4')
    run(['ffmpeg', '-v', 'error', '-y', *inputs, '-filter_complex', ';'.join(fc), '-map', f'[{last}]', '-t', f'{total:.3f}',
         '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', capvid])
    # sound: voice + quiet music bed, faded out, to about -16 LUFS
    vo = os.path.join(tmp, 'vo.wav')
    pcm = (np.concatenate([audio, np.zeros(int(1.4 * SR), np.float32)]) * 32767).clip(-32768, 32767).astype('<i2')
    import wave
    with wave.open(vo, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
    out = os.path.join(outdir, f'{name}-ad.mp4')
    af = (f"[1:a]volume=0.16,afade=t=out:st={total - 1.6:.3f}:d=1.6[m];[0:a][m]amix=inputs=2:duration=first:normalize=0,"
          f"loudnorm=I=-16:TP=-1.5:LRA=11,aresample={SR}[a]")
    run(['ffmpeg', '-v', 'error', '-y', '-i', vo, '-stream_loop', '-1', '-i', os.path.join(src, 'music.mp3'), '-i', capvid,
         '-filter_complex', af, '-map', '2:v', '-map', '[a]', '-t', f'{total:.3f}', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k',
         '-movflags', '+faststart', out])
    print('  ->', out, f'{total:.1f}s')


if __name__ == '__main__':
    src, outdir = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]); os.makedirs(outdir, exist_ok=True)
    wt = word_times(src)
    for n in (sys.argv[3:] or list(ADS)): build(n, src, outdir, wt)
