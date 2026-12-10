# Build the 5 Emma & Bailey viral-topic remakes (vertical Shorts, 1080x1920) in the Higgsfield sandbox.
# Joseph 2026-12-10: "Words approved, make all 5" (words: SCRIPTS.md). Made for kids. No AI label (animated). No prices.
# Inputs in ~/vr: t0/t3/t4.mp3 (picked song takes), e0/e1/e2.wav (Evie's last line), bark0..2.mp3 (one licensed
# Epidemic download per song video), n0..n5.wav (story lines), s1..s6.png (story pictures), house.png (line drawing),
# ~/ytad/trailer.mp4 (our own Emma & Bailey footage), ~/ytad/bed.mp3 (our own music bed), ~/vr/autocolor.py.
# n4.wav is trimmed to start at 3.15 s (the voice mumbled before "Bailey tried").
# Usage: python3 build_remakes.py song 0|1|2  |  story  |  house        Output: ~/vr/out/*.mp4
import os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
os.chdir(os.path.expanduser('~/vr')); os.makedirs('out', exist_ok=True); os.makedirs('w', exist_ok=True)
F = '/usr/share/fonts/truetype/higgsfield/Montserrat-ExtraBold.ttf'
f = lambda n: ImageFont.truetype(F, n); W, H = 1080, 1920; G = (30, 95, 40); Y = (253, 216, 53)
FOOT = 'Subscribe: @Coloryourdog'
POOL = [75, 64, 87, 93, 97, 33, 36, 68, 72, 84, 90, 95, 79, 40, 50, 58]   # never 100+: the trailer's own end screen
# Cue times come from faster-whisper word timings of each picked take (checked by hand; the cards show the approved
# words even where the singer slurs them). ('L', t, text) lyric · ('S'/'O', t) SAFE PAWS!/OOPS PAWS! answer card.
SONGS = [
    {'take': 't0', 'evie': 'e0', 'slug': 'bailey-rides-the-bus', 'title': 'Bailey Rides the Bus', 'end': 43.6,
     'cues': [('L', 10.2, "Here comes the bus, it's big and yellow,"), ('L', 12.5, 'Wait on the sidewalk, nice and mellow!'),
              ('L', 14.6, 'Sit on down, stay in your seat,'), ('L', 17.0, 'Hands inside and quiet feet!'),
              ('L', 19.1, 'Wait till it stops before you stand,'), ('L', 21.3, 'Stay where the driver sees you,'),
              ('L', 23.3, "and take a grown-up's hand!"), ('L', 27.3, 'When we get off, we walk out wide,'),
              ('L', 29.5, "Ten big steps to the driver's side!"), ('L', 31.6, 'Sit on down, stay in your seat,'),
              ('L', 33.9, 'Hands inside and quiet feet!'), ('L', 36.1, 'Wait till it stops before you stand,'),
              ('L', 38.2, 'Stay where the driver sees you,'), ('L', 40.3, "and take a grown-up's hand!")],
     'barks': [15.35, 16.6, 32.35, 33.6]},
    {'take': 't3', 'evie': 'e1', 'slug': 'where-did-bailey-go', 'title': 'Where Did Bailey Go?', 'end': 35.4,
     'cues': [('L', 4.1, 'Bailey, Bailey, where did you go?'), ('L', 6.7, 'Under the table? Behind the bow?'),
              ('L', 10.5, 'Where did Bailey go?'), ('L', 12.9, "I won't look alone, oh no!"),
              ('L', 14.7, 'No open doors, no pool, no street,'), ('L', 17.0, 'I tell my grown-up, and we look as a team!'),
              ('L', 19.5, 'There you are, you silly pup!'), ('L', 22.1, 'Now we both stay close, buttercup!'),
              ('L', 24.8, 'Where did Bailey go?'), ('L', 27.0, "I won't look alone, oh no!"),
              ('L', 29.4, 'No open doors, no pool, no street,'), ('L', 32.0, 'I tell my grown-up, and we look as a team!')],
     'barks': [12.1, 21.95, 26.75]},
    {'take': 't4', 'evie': 'e2', 'slug': 'safe-paws-or-oops-paws', 'title': 'Safe Paws or Oops Paws?', 'end': 40.0,
     'cues': [('L', 7.6, 'Safe paws or oops paws?'), ('L', 9.7, 'Shout it out, you know the cause!'),
              ('L', 11.8, 'Holding hands to cross the street?'), ('S', 13.5),
              ('L', 16.1, 'Climbing up the kitchen seat?'), ('O', 18.9),
              ('L', 20.1, 'Helmet on before you ride?'), ('S', 21.4),
              ('L', 24.1, 'Running off to play outside, alone?'), ('O', 27.0),
              ('L', 28.1, 'Safe paws or oops paws?'), ('L', 29.7, 'Shout it out, you know the cause!'),
              ('L', 35.8, 'Safe paws or oops paws?'), ('L', 37.7, 'Shout it out, you know the cause!')],
     'barks': [9.4, 15.75, 19.85, 23.85, 27.75]},
]
STORY = ['One winter morning, Bailey woke up and saw something new. The whole yard was white!',
         '"First we bundle up. Hat, scarf, mittens and boots!" Bailey got his cozy red sweater.',   # the voice dropped "Emma said"
         'Bailey jumped into the snow. Poof! It was cold and soft and tickly.',
         'Together they built a snow-dog, with a carrot for a nose. Bailey gave it a happy bark.',
         'Bailey tried to eat the snow. "No, Bailey," said Emma. "Snow isn\'t for eating. Let\'s go drink some water."',
         'Back inside, warm and cozy, Bailey watched his snow-dog through the window. It was the best first snow ever. The end!']

def run(*a): subprocess.run(['ffmpeg', '-v', 'error', '-y'] + list(a), check=True)
def dur(p): return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]))
def wrap(d, s, font, maxw):
    out, line = [], ''
    for w in s.split():
        t = (line + ' ' + w).strip()
        if d.textlength(t, font=font) <= maxw: line = t
        else: out.append(line); line = w
    out.append(line); return out
def box(d, text, size, y_mid=None, y_bottom=None, fill=(255, 255, 255, 240), ink=G, pad=35):
    lines = wrap(d, text, f(size), W - 180); lh = int(size * 1.22); h = len(lines) * lh + 2 * pad
    y0 = y_mid - h / 2 if y_mid is not None else y_bottom - h
    d.rounded_rectangle([60, y0, W - 60, y0 + h], 44, fill=fill)
    for i, l in enumerate(lines):
        lw = d.textlength(l, font=f(size)); d.text(((W - lw) / 2, y0 + pad + i * lh), l, font=f(size), fill=ink)
def card(name, top, big=None, title=None, answer=None, end=None, foot=None, small=None):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([60, 70, W - 60, 190], 40, fill=Y); tw = d.textlength(top, font=f(56)); d.text(((W - tw) / 2, 95), top, font=f(56), fill=G)
    if title: box(d, title, 96, y_mid=H / 2, fill=Y)
    if big: box(d, big, 72, y_bottom=H - 300)
    if small: box(d, small, 50, y_bottom=H - 120, fill=(255, 255, 255, 235), pad=28)
    if answer:
        ok = answer == 'S'; box(d, 'SAFE PAWS!' if ok else 'OOPS PAWS!', 130, y_mid=H / 2 + 120,
                                 fill=(46, 160, 67) if ok else (245, 124, 0), ink=(255, 255, 255), pad=50)
    if end: box(d, end, 88, y_mid=H / 2, fill=Y, pad=45)
    if foot:
        fw = d.textlength(foot, font=f(44)); d.rounded_rectangle([(W - fw) / 2 - 30, H - 200, (W + fw) / 2 + 30, H - 120], 36, fill=Y); d.text(((W - fw) / 2, H - 190), foot, font=f(44), fill=G)
    im.save(name)
def overlay(bg, layers, T, out):   # layers: [(png, start, end)]
    ins = ['-i', bg] + sum([['-i', p] for p, a, b in layers], []); fc = ''; last = '0:v'
    for i, (p, a, b) in enumerate(layers):
        fc += f"{';' if fc else ''}[{last}][{i + 1}:v]overlay=0:0:enable='between(t,{a:.2f},{b:.2f})'[v{i}]"; last = f'v{i}'
    run(*ins, '-filter_complex', fc, '-map', f'[{last}]', '-c:v', 'libx264', '-crf', '19', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-t', '%.2f' % T, out)
def mux(v, a, out): run('-i', v, '-i', a, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out)

def song(k):
    s = SONGS[k]; mp3 = s['take'] + '.mp3'; SD = dur(mp3); ev = s['evie'] + '.wav'; ED = dur(ev); T = SD + 0.4 + ED + 1.6
    top = "BAILEY'S SAFETY SONG"; cues = s['cues']; L = []
    card('w/plain.png', top); L.append(('w/plain.png', 0, T))
    card('w/title.png', top, title=s['title']); L.append(('w/title.png', 0, cues[0][1] - 0.15))
    for i, c in enumerate(cues):
        if c[0] == 'L':   # a line stays until the next sung line (at most 3.5 s past a long gap); a question stays under its answer
            nl = next((x[1] for x in cues[i + 1:] if x[0] == 'L'), s['end'] + 0.3)
            b = nl - 0.15 if i + 1 < len(cues) and cues[i + 1][0] != 'L' else min(nl - 0.15, c[1] + 3.8)
            card(f'w/c{i}.png', top, big=c[2]); L.append((f'w/c{i}.png', max(0, c[1] - 0.15), b))
        else:             # answer card stays until the next sung line
            nl = next(x[1] for x in cues[i + 1:]); card(f'w/c{i}.png', top, answer=c[0]); L.append((f'w/c{i}.png', c[1], nl - 0.15))
    card('w/end.png', top, end='Sing it with a grown-up!', foot=FOOT); L.append(('w/end.png', SD, T))
    n = int(T // 4) + 1; lst = []
    for q in range(n):
        st = POOL[(q + k * 5 + 2) % len(POOL)]
        run('-ss', str(st), '-t', '4', '-i', os.path.expanduser('~/ytad/trailer.mp4'), '-vf', 'scale=1080:1920,setsar=1,fps=30', '-an', '-c:v', 'libx264', '-crf', '19', '-preset', 'fast', '-pix_fmt', 'yuv420p', f'w/b{q}.mp4')
        lst.append(f"file 'b{q}.mp4'")
    open('w/l.txt', 'w').write('\n'.join(lst) + '\n')
    run('-f', 'concat', '-safe', '0', '-i', 'w/l.txt', '-t', '%.2f' % T, '-c', 'copy', 'w/bg.mp4')
    overlay('w/bg.mp4', L, T, 'w/v.mp4')
    barks = s['barks']; ai = ['-i', mp3, '-i', ev] + sum([['-i', f'bark{k}.mp3'] for _ in barks], [])
    af = f'[0:a]aresample=48000,afade=out:st={SD - 1.5:.2f}:d=1.5[s];[1:a]aresample=48000,adelay={int((SD + 0.4) * 1000)}|{int((SD + 0.4) * 1000)},volume=1.6[e]'; mix = '[s][e]'
    for i, t in enumerate(barks):
        af += f';[{i + 2}:a]aresample=48000,volume=0.55,adelay={int(t * 1000)}|{int(t * 1000)}[k{i}]'; mix += f'[k{i}]'
    af += f';{mix}amix=inputs={2 + len(barks)}:normalize=0,loudnorm=I=-16:TP=-1.5[a]'
    run(*ai, '-filter_complex', af, '-map', '[a]', '-t', '%.2f' % T, '-c:a', 'pcm_s16le', 'w/a.wav')
    out = f"out/remake{k + 1}-{s['slug']}.mp4"; mux('w/v.mp4', 'w/a.wav', out); print(out, 'T %.1f, cards %d, barks %d' % (T, len(L), len(barks)))

def story():
    top = "BAILEY'S FIRST SNOW"; GAP = 0.7; XF = 0.5; starts, durs, t = [], [], 0.6
    for i in range(6):
        d = dur(f'n{i}.wav'); starts.append(t); durs.append(d + GAP + (0.6 if i == 0 else 0)); t += d + GAP
    durs[0] -= 0.6; END = 4.5; T = t + END
    # each picture: slow zoom in (Ken Burns), crossfaded; picture 6 holds under the end card
    for i in range(6):
        D = durs[i] + XF + (END if i == 5 else 0) + (0.6 if i == 0 else 0); fr = int(D * 30) + 1
        run('-i', f's{i + 1}.png', '-vf', f"scale=1620:-2,crop=1620:2880,zoompan=z='1+0.08*on/{fr}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={fr}:s=1080x1920:fps=30,setsar=1",
            '-t', '%.2f' % D, '-c:v', 'libx264', '-crf', '18', '-preset', 'fast', '-pix_fmt', 'yuv420p', f'w/p{i}.mp4')
    ins = sum([['-i', f'w/p{i}.mp4'] for i in range(6)], []); fc = ''; last = '0:v'; off = 0
    for i in range(1, 6):
        off = starts[i] - XF / 2 if i > 1 else starts[1] - XF / 2
        fc += f"{';' if fc else ''}[{last}][{i}:v]xfade=transition=fade:duration={XF}:offset={off:.2f}[x{i}]"; last = f'x{i}'
    run(*ins, '-filter_complex', fc, '-map', f'[{last}]', '-t', '%.2f' % T, '-c:v', 'libx264', '-crf', '18', '-preset', 'fast', '-pix_fmt', 'yuv420p', 'w/sbg.mp4')
    L = []; card('w/plain.png', top); L.append(('w/plain.png', 0, T))
    for i in range(6):
        card(f'w/n{i}.png', top, small=STORY[i]); L.append((f'w/n{i}.png', starts[i] - 0.1, starts[i] + durs[i] - GAP + 0.3))
    card('w/end.png', top, end='Merry Christmas from Emma & Bailey!', foot=FOOT); L.append(('w/end.png', t + 0.2, T))
    overlay('w/sbg.mp4', L, T, 'w/v.mp4')
    ai = sum([['-i', f'n{i}.wav'] for i in range(6)], []) + ['-stream_loop', '-1', '-i', os.path.expanduser('~/ytad/bed.mp3')]
    af = ''.join(f'[{i}:a]aresample=48000,adelay={int(starts[i] * 1000)}|{int(starts[i] * 1000)}[n{i}];' for i in range(6))
    af += f'[6:a]aresample=48000,volume=0.16,afade=out:st={T - 2:.2f}:d=2[m];' + ''.join(f'[n{i}]' for i in range(6)) + '[m]amix=inputs=7:normalize=0,loudnorm=I=-16:TP=-1.5[a]'
    run(*ai, '-filter_complex', af, '-map', '[a]', '-t', '%.2f' % T, '-c:a', 'pcm_s16le', 'w/a.wav')
    mux('w/v.mp4', 'w/a.wav', 'out/remake4-baileys-first-snow.mp4'); print('story T %.1f starts %s' % (T, [round(x, 1) for x in starts]))

def house():
    os.makedirs('w/h', exist_ok=True); subprocess.run(['python3', 'autocolor.py', 'house.png', 'w/h'], check=True)
    FPS, DUR = 24, 21.0; ST = [2.0, 5.0, 8.0, 11.0]; TT, TU = 14.0, 17.5
    PW = 900; PH = int(PW * 1608 / 1200)
    Ls = [Image.open(f'w/h/L_base.png').convert('RGB')] + [Image.open(f'w/h/L{i}.png').convert('RGB') for i in range(4)]
    Ls = [x.resize((PW, PH), Image.LANCZOS) for x in Ls]
    def page_at(t):
        for i, s in enumerate(ST):
            if t < s: return Ls[i]
            if t < s + 0.7: return Image.blend(Ls[i], Ls[i + 1], (t - s) / 0.7)
        return Ls[-1]
    def ct(d, y, s, n, fill):
        w = d.textlength(s, font=f(n)); d.text(((W - w) / 2, y), s, font=f(n), fill=fill)
    os.makedirs('w/hf', exist_ok=True)
    for k in range(int(DUR * FPS)):
        t = k / FPS; im = Image.new('RGB', (W, H), (46, 125, 50)); d = ImageDraw.Draw(im)
        ct(d, 70, 'COLOR WITH ME!', 84, Y); ct(d, 180, "Emma & Bailey's House", 54, (255, 255, 255))
        x0 = (W - PW) // 2; y0 = 300
        d.rounded_rectangle([x0 - 12, y0 - 12, x0 + PW + 12, y0 + PH + 12], 24, fill=(255, 255, 255)); im.paste(page_at(t), (x0, y0)); yb = y0 + PH + 50
        if t < TT: ct(d, yb, 'Watch it fill with color!', 52, (255, 255, 255))
        elif t < TU: s = min(1, (t - TT) / 0.4); ct(d, yb - 10, 'Grab your crayons!', int(84 * (0.6 + 0.4 * s)), Y)
        else:
            fw = d.textlength(FOOT, font=f(52)); d.rounded_rectangle([(W - fw) / 2 - 34, yb - 10, (W + fw) / 2 + 34, yb + 84], 42, fill=Y); ct(d, yb + 6, FOOT, 52, G)
        im.save(f'w/hf/{k:04d}.jpg', quality=90)
    run('-framerate', str(FPS), '-i', 'w/hf/%04d.jpg', '-stream_loop', '-1', '-i', os.path.expanduser('~/ytad/bed.mp3'),
        '-filter_complex', f'[1:a]volume=0.8,afade=out:st={DUR - 2}:d=2,loudnorm=I=-16:TP=-1.5[a]', '-map', '0:v', '-map', '[a]',
        '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20', '-c:a', 'aac', '-b:a', '160k', '-t', str(DUR), '-movflags', '+faststart', 'out/remake5-color-emma-baileys-house.mp4')
    print('house done')

if __name__ == '__main__':
    {'song': lambda: song(int(sys.argv[2])), 'story': story, 'house': house}[sys.argv[1]]()
