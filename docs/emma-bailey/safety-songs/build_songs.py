# Build Bailey's Safety Songs (vertical Shorts) in the Higgsfield sandbox.
# Joseph 2026-12-10: "Songs approved", "Go 36 credits".
# Inputs in ~/songs: t{N}.mp3 (picked song takes), e{K}.wav (Evie's last line), bark.mp3 (one licensed download per video:
# bark0.mp3, bark1.mp3, bark2.mp3), ~/ytad/trailer.mp4 (our own Emma & Bailey footage, 720x1280).
# Output: ~/songs/out/song{K}-{slug}.mp4  (1080x1920, 30 fps). No AI label (animated). Made for kids.
import json, os, re, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
os.chdir(os.path.expanduser('~/songs')); os.makedirs('out', exist_ok=True); os.makedirs('w', exist_ok=True)
F = '/usr/share/fonts/truetype/higgsfield/Montserrat-ExtraBold.ttf'
f = lambda n: ImageFont.truetype(F, n); W, H = 1080, 1920; G = (30, 95, 40); Y = (253, 216, 53)
TOP = "BAILEY'S SAFETY SONG"; FOOT = 'Subscribe: @Coloryourdog'
POOL = [75, 64, 87, 93, 97, 33, 36, 68, 72, 84, 90, 95, 20, 40, 50, 58]   # never 100+: the trailer's own end screen
SONGS = [
    {'take': 't0', 'evie': 'e0', 'slug': 'look-left-look-right',
     'chorus': ["Look left! Look right!", "Look left again, then we're all right!", "Walk, don't run, and cross together,", "Safe and sound in any weather!"],
     'barks': [('look', 'left'), ('look', 'right')]},
    {'take': 't2', 'evie': 'e1', 'slug': 'stop-and-stay',
     'chorus': ["Stop and stay! Stop and stay!", "Don't go looking, don't run away!", "Find a worker, or a mom with kids,", "Tell them my grown-up's number, just like this!"],
     'barks': [('and', 'stay')]},
    {'take': 't4', 'evie': 'e2', 'slug': 'my-body-belongs-to-me',
     'chorus': ["My body belongs to me!", "If something feels wrong, I say NO and I get away!", "Then I tell a grown-up I trust that day,", "Telling is brave in every way!"],
     'barks': [('to', 'me')]},
]
norm = lambda w: re.sub(r'[^a-z]', '', w.lower())
def dur(p): return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]))
def wrap(d, s, font, maxw):
    out, line = [], ''
    for w in s.split():
        t = (line + ' ' + w).strip()
        if d.textlength(t, font=font) <= maxw: line = t
        else: out.append(line); line = w
    out.append(line); return out
def card(name, big=None, foot=None, end=None):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([60, 70, W - 60, 190], 40, fill=Y); tw = d.textlength(TOP, font=f(56)); d.text(((W - tw) / 2, 95), TOP, font=f(56), fill=G)
    if big:
        lines = wrap(d, big, f(72), W - 180); h = len(lines) * 88 + 70; y0 = H - 300 - h
        d.rounded_rectangle([60, y0, W - 60, y0 + h], 44, fill=(255, 255, 255, 240))
        for i, l in enumerate(lines):
            lw = d.textlength(l, font=f(72)); d.text(((W - lw) / 2, y0 + 35 + i * 88), l, font=f(72), fill=G)
    if end:
        lines = wrap(d, end, f(90), W - 200); h = len(lines) * 108 + 90; y0 = (H - h) / 2
        d.rounded_rectangle([60, y0, W - 60, y0 + h], 50, fill=Y)
        for i, l in enumerate(lines):
            lw = d.textlength(l, font=f(90)); d.text(((W - lw) / 2, y0 + 45 + i * 108), l, font=f(90), fill=G)
    if foot:
        fw = d.textlength(foot, font=f(44)); d.rounded_rectangle([(W - fw) / 2 - 30, H - 200, (W + fw) / 2 + 30, H - 120], 36, fill=Y); d.text(((W - fw) / 2, H - 190), foot, font=f(44), fill=G)
    im.save(name)
from faster_whisper import WhisperModel
M = WhisperModel('base', compute_type='int8')
for k in map(int, sys.argv[1:] or ['0', '1', '2']):
    s = SONGS[k]; mp3 = s['take'] + '.mp3'; SD = dur(mp3)
    seg, _ = M.transcribe(mp3, word_timestamps=True)
    WS = [{'w': norm(w.word), 's': w.start, 'e': w.end} for x in seg for w in x.words if norm(w.word)]
    # chorus line times: find each line's first two words in order, twice (two choruses)
    events, pos = [], 0
    for rep in range(2):
        for line in s['chorus']:
            fw = [norm(x) for x in line.split()[:2]]
            hit = next((j for j in range(pos, len(WS) - 1) if [WS[j]['w'], WS[j + 1]['w']] == fw), None)
            if hit is None: hit = next((j for j in range(pos, len(WS)) if WS[j]['w'] == fw[0]), None)   # misheard 2nd word ("telling his")
            if hit is not None: events.append((WS[hit]['s'], line)); pos = hit + 1
    # each card stays until the next card, or 1.0 s after the line's last word for the last line of a chorus
    cards = []
    for i, (t, line) in enumerate(events):
        nxt = events[i + 1][0] if i + 1 < len(events) and (i + 1) % len(s['chorus']) else None
        if nxt is None:
            lw = norm(line.split()[-1]); end = next((w['e'] for w in WS if w['s'] >= t and w['w'] == lw), t + 3) + 1.0
        else: end = nxt
        cards.append((max(0, t - 0.15), end, line))
    barks = sorted({round(WS[j + 1]['e'] + 0.05, 2) for j in range(len(WS) - 1) for a, b in s['barks'] if (WS[j]['w'], WS[j + 1]['w']) == (a, b)})
    ev = s['evie'] + '.wav'; ED = dur(ev); T = SD + 0.4 + ED + 1.6
    # overlay timeline: plain top pill, lyric cards, end card from SD
    card('w/plain.png')
    for i, (a, b, line) in enumerate(cards): card(f'w/c{i}.png', big=line)
    card('w/end.png', end='Sing it with a grown-up!', foot=FOOT)
    # background: our trailer footage in 4 s pieces
    n = int(T // 4) + 1; L = []
    for q in range(n):
        st = POOL[(q + k * 5) % len(POOL)]
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(st), '-t', '4', '-i', os.path.expanduser('~/ytad/trailer.mp4'), '-vf', 'scale=1080:1920,setsar=1,fps=30', '-an', '-c:v', 'libx264', '-crf', '19', '-preset', 'fast', '-pix_fmt', 'yuv420p', f'w/b{q}.mp4'], check=True)
        L.append(f"file 'b{q}.mp4'")
    open('w/l.txt', 'w').write('\n'.join(L) + '\n')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', 'w/l.txt', '-t', '%.2f' % T, '-c', 'copy', 'w/bg.mp4'], check=True)
    ins = ['-i', 'w/bg.mp4', '-i', 'w/plain.png'] + sum([['-i', f'w/c{i}.png'] for i in range(len(cards))], []) + ['-i', 'w/end.png']
    fc = '[0:v][1:v]overlay=0:0[v0]'; last = 'v0'
    for i, (a, b, line) in enumerate(cards):
        fc += f";[{last}][{i + 2}:v]overlay=0:0:enable='between(t,{a:.2f},{b:.2f})'[v{i + 1}]"; last = f'v{i + 1}'
    fc += f";[{last}][{len(cards) + 2}:v]overlay=0:0:enable='gte(t,{SD:.2f})'[vo]"
    subprocess.run(['ffmpeg', '-v', 'error', '-y'] + ins + ['-filter_complex', fc, '-map', '[vo]', '-c:v', 'libx264', '-crf', '19', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-t', '%.2f' % T, 'w/v.mp4'], check=True)
    # audio: song, barks (quieter than the singing), Evie after the song ends (never over the song)
    bark = f'bark{k}.mp3'; ai = ['-i', mp3, '-i', ev] + sum([['-i', bark] for _ in barks], [])
    af = f'[0:a]aresample=48000,afade=out:st={SD - 1.5:.2f}:d=1.5[s];[1:a]aresample=48000,adelay={int((SD + 0.4) * 1000)}|{int((SD + 0.4) * 1000)},volume=1.6[e]'
    mix = '[s][e]'
    for i, t in enumerate(barks):
        af += f';[{i + 2}:a]aresample=48000,volume=0.55,adelay={int(t * 1000)}|{int(t * 1000)}[k{i}]'; mix += f'[k{i}]'
    af += f';{mix}amix=inputs={2 + len(barks)}:normalize=0,loudnorm=I=-16:TP=-1.5[a]'
    out = f"out/song{k + 1}-{s['slug']}.mp4"
    subprocess.run(['ffmpeg', '-v', 'error', '-y'] + ai + ['-filter_complex', af, '-map', '[a]', '-t', '%.2f' % T, '-c:a', 'pcm_s16le', 'w/a.wav'], check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'w/v.mp4', '-i', 'w/a.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out], check=True)
    print(out, 'song %.1f s, total %.1f s, cards %d, barks %s' % (SD, T, len(cards), barks), flush=True)
