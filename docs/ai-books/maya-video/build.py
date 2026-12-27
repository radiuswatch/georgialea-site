"""Maya's AI Books video for sparkstudiosai.com/books.php (Joseph, 2026-12-27: "a video under them with maya explaining what
the books are about"; script guide: "Maya asking viewers how would they like to find out more about AI and how to create anything
that their minds can think of").

One 5 s Seedance 2.5 talking shot per line (rule 16), each QA'd on its own. This joins them as a square 1080x1080 video:
lines trimmed to the speech, word-lit captions (news_ad.py style), the matching book cover beside Maya while she names it,
an "AI-created spokesperson" tag, and the last line ("Find the AI Books at Spark Studios.") spoken over the end card with the
web address (rule 15). Labels are stripped and loudness set to -16 LUFS.

Usage: python3 build.py CLIPDIR OUT.mp4      (CLIPDIR holds l1.mp4 .. l8.mp4)
"""
import json, os, subprocess, sys, tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../spark-studio/maya'))
from news_ad import caption_png, chunks

D = os.path.dirname(os.path.abspath(__file__))
COV = os.path.join(D, '../covers')
S = 1080
F_XB = '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'
F_SB = '/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'
LINES = json.load(open(os.path.join(D, 'lines.json')))
COVER_AT = {4: 'simply', 5: 'beginners', 6: 'pros'}
FIX = {'AAI': 'AI', 'A.I.': 'AI', 'Townel': 'Townsel', 'Taunel': 'Townsel', 'Town-sell': 'Townsel', 'Townsell': 'Townsel'}


def run(*a): subprocess.run(a, check=True)


def words_of(path, model, script):
    a = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout
    segs, _ = model.transcribe(np.frombuffer(a, np.float32), word_timestamps=True, language='en')
    ws = [[float(w.start), float(w.end), w.word.strip()] for s in segs for w in s.words if w.word.strip()]
    # captions show the script's own words (spelling, the author's name); times come from the speech
    sw = script.split()
    if len(sw) == len(ws):
        for w, t in zip(ws, sw): w[2] = t
    else:
        for w in ws:
            core = w[2].rstrip('.,?!'); w[2] = FIX.get(core, core) + w[2][len(core):]
    return ws


def tag(path):
    f = ImageFont.truetype(F_SB, 28); t = 'AI-created spokesperson'
    tw = ImageDraw.Draw(Image.new('RGBA', (9, 9))).textlength(t, font=f)
    im = Image.new('RGBA', (int(tw) + 40, 52), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, 51), 26, fill=(0, 0, 0, 150)); d.text((20, 10), t, font=f, fill=(255, 255, 255)); im.save(path)


def cover_card(slug, path):
    c = Image.open(os.path.join(COV, f'cover-{slug}.jpg')).convert('RGB').resize((300, 450))
    im = Image.new('RGBA', (316, 466), (255, 255, 255, 235)); im.paste(c, (8, 8)); im.save(path)


def end_card(path):
    im = Image.new('RGB', (S, S), (9, 13, 28)); d = ImageDraw.Draw(im)
    for y in range(S):   # soft blue to violet glow
        k = y / S; d.line([(0, y), (S, y)], fill=(int(9 + 25 * k), int(13 + 8 * k), int(28 + 40 * k)))
    x = 105
    for slug in ('simply', 'beginners', 'pros'):
        c = Image.open(os.path.join(COV, f'cover-{slug}.jpg')).convert('RGB').resize((270, 405)); im.paste(c, (x, 210)); x += 300
    f1 = ImageFont.truetype(F_XB, 64); f2 = ImageFont.truetype(F_SB, 40); f3 = ImageFont.truetype(F_XB, 58)
    def ctr(y, t, f, col):
        w = d.textlength(t, font=f); d.text(((S - w) / 2, y), t, font=f, fill=col)
    ctr(80, 'AI Books', f1, (255, 255, 255)); ctr(660, 'by Joseph Townsel', f2, (200, 210, 240))
    d.rounded_rectangle((170, 760, S - 170, 860), 50, fill=(124, 58, 237)); ctr(778, 'Get the books', f3, (255, 255, 255))
    ctr(905, 'sparkstudiosai.com/books', ImageFont.truetype(F_XB, 52), (255, 255, 255))
    im.save(path)


def main():
    src, out = sys.argv[1], sys.argv[2]
    from faster_whisper import WhisperModel
    model = WhisperModel('medium', device='cpu', compute_type='int8')
    tmp = tempfile.mkdtemp()
    parts, words, t0 = [], [], 0.0
    for n in range(1, 9):
        p = os.path.join(src, f'l{n}.mp4'); ws = words_of(p, model, LINES[n - 1])
        a = max(0.0, ws[0][0] - 0.15); dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout)
        b = min(dur, ws[-1][1] + (0.9 if n == 8 else 0.45))
        seg = f'{tmp}/s{n}.mp4'
        run('ffmpeg', '-v', 'error', '-y', '-ss', f'{a:.3f}', '-to', f'{b:.3f}', '-i', p, '-vf', f'scale={S}:{S},fps=30,setsar=1', '-af', 'aresample=48000',
            '-c:v', 'libx264', '-crf', '16', '-preset', 'fast', '-c:a', 'aac', '-b:a', '192k', seg)
        sd = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', seg], capture_output=True, text=True).stdout)
        parts.append((n, seg, t0, sd)); words += [[w[0] - a + t0, w[1] - a + t0, w[2], n] for w in ws]; t0 += sd
    lst = f'{tmp}/l.txt'; open(lst, 'w').write(''.join(f"file '{s}'\n" for _, s, _, _ in parts))
    run('ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', f'{tmp}/talk.mp4')
    card_at = parts[7][2]; total = t0 + 2.0
    json.dump([w[:3] for w in words], open(os.path.join(os.path.dirname(out) or '.', 'words.json'), 'w'))
    tag(f'{tmp}/tag.png'); end_card(f'{tmp}/end.png')
    for n, slug in COVER_AT.items(): cover_card(slug, f'{tmp}/cov{n}.png')
    # captions for lines 1-7 (line 8 is on the end card)
    caps = []
    body = [w for w in words if w[3] < 8]
    for ch in chunks([w[:3] for w in body]):
        for wi, (s, e, _) in enumerate(ch):
            nxt = ch[wi + 1][0] if wi + 1 < len(ch) else e + 0.25
            pth = f'{tmp}/c{len(caps)}.png'; caption_png([w for _, _, w in ch], wi, pth); caps.append([pth, s, nxt])
    for i in range(len(caps) - 1): caps[i][2] = min(caps[i][2], caps[i + 1][1] - 0.034)
    inputs = ['-i', f'{tmp}/talk.mp4', '-loop', '1', '-i', f'{tmp}/tag.png']
    g = ['[0:v]tpad=stop_mode=clone:stop_duration=3,setsar=1[v0]', '[v0][1:v]overlay=26:26:shortest=1[v1]']; last = 'v1'; k = 2
    for n in COVER_AT:
        _, _, s0, sd = parts[n - 1]
        inputs += ['-loop', '1', '-i', f'{tmp}/cov{n}.png']
        g.append(f"[{k}:v]format=rgba,fade=t=in:st={s0:.2f}:d=0.25:alpha=1,fade=t=out:st={s0 + sd - 0.25:.2f}:d=0.25:alpha=1[cv{k}]")
        g.append(f"[{last}][cv{k}]overlay={S - 316 - 30}:250:enable='between(t,{s0:.2f},{s0 + sd:.2f})':shortest=1[v{k}]"); last = f'v{k}'; k += 1
    for pth, s, e in caps:
        inputs += ['-i', pth]
        g.append(f"[{last}][{k}:v]overlay=0:{S - 300}:enable='between(t,{s:.2f},{e:.2f})'[v{k}]"); last = f'v{k}'; k += 1
    inputs += ['-loop', '1', '-i', f'{tmp}/end.png']
    g.append(f"[{k}:v]scale={S}:{S},format=rgba,fade=t=in:st={card_at:.2f}:d=0.35:alpha=1[ec]")
    g.append(f"[{last}][ec]overlay=0:0:enable='gte(t,{card_at:.2f})',format=yuv420p[v]")
    g.append(f'[0:a]apad=whole_dur={total:.2f},loudnorm=I=-16:TP=-1.5:LRA=11[a]')
    run('ffmpeg', '-v', 'error', '-y', *inputs, '-filter_complex', ';'.join(g), '-map', '[v]', '-map', '[a]', '-t', f'{total:.2f}',
        '-map_metadata', '-1', '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k',
        '-ar', '48000', '-movflags', '+faststart', out)
    print('built', out, f'{total:.1f}s', 'end card at', f'{card_at:.2f}s')


if __name__ == '__main__':
    main()
