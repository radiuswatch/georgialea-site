# Emma & Bailey Shorts Factory (runs in the Higgsfield sandbox). Joseph 2026-12-10: "Yes build it".
# One spec file per Short (see specs/*.json and README.md). Work folder per Short: ~/factory/<slug>/ (never shared,
# so two builds can run side by side).
#   python3 factory.py plan  SPEC          -> requests.json (generation requests) + cost estimate
#   python3 factory.py fetch SPEC name=url ...   -> downloads results into the work folder (take0.mp3, evie.wav, n0.wav, p0.png, bark.mp3 ...)
#   python3 factory.py check SPEC          -> listens to every take / line, scores it against the approved words,
#                                            picks the best song take, trims mumbles off voice lines, lists what to remake
#   python3 factory.py build SPEC          -> out.mp4 (song | story | coloring template), cue times found automatically
#   python3 factory.py qa    SPEC          -> qa.jpg contact sheet + qa.json (length, loudness, words found)
# House rules built in: made for kids, no AI label on animated videos, no prices, Subscribe end card,
# trailer footage never from 100 s on (the trailer's own end screen).
import json, os, re, subprocess, sys
from difflib import SequenceMatcher
from PIL import Image, ImageDraw, ImageFont

HOME = os.path.expanduser('~')
TRAILER, BED = f'{HOME}/ytad/trailer.mp4', f'{HOME}/ytad/bed.mp3'
EVIE = '7a6845a2-5865-5669-a0ca-8fc8d8e96528'                       # narrator preset voice (never a cloned voice)
REFS = ['de7b9b4e-97d7-4ff1-a43b-38c2097d30f2', '182f00b7-d733-43ea-a8f5-be2bebfc06e6']   # Emma, Bailey reference pictures
PRICE = {'music': 5.4, 'voice': 0.2, 'image': 0.75}                  # credits, checked 2026-12-10
POOL = [75, 64, 87, 93, 97, 33, 36, 68, 72, 84, 90, 95, 79, 40, 50, 58]
FONT = '/usr/share/fonts/truetype/higgsfield/Montserrat-ExtraBold.ttf'
W, H = 1080, 1920; G = (30, 95, 40); Y = (253, 216, 53); FOOT = 'Subscribe: @Coloryourdog'
COLORS = {'green': (46, 160, 67), 'orange': (245, 124, 0), 'red': (220, 50, 50), 'blue': (30, 110, 220)}
STYLE = ('Cheerful preschool sing-along song, 112 bpm, ukulele, glockenspiel, hand claps, light drums. Sung clearly and slowly '
         'by a bright, warm young girl singer, every word easy to understand. Short 1-second intro, no long outro.')
PIC = ('Warm, high-quality 3D animated children\'s movie style, soft lighting, the same Emma (young Black girl with braided '
       'pigtails) and Bailey (white and tan fluffy puppy) as in the reference pictures. Vertical picture. ')
LINEART = ('Black and white coloring book line art for kids, thick clean outlines, no shading, no gray, plain white background, '
           'large simple shapes that are easy to color. ')

f = lambda n: ImageFont.truetype(FONT, n)
norm = lambda w: re.sub(r'[^a-z]', '', w.lower())
def sh(*a): subprocess.run(['ffmpeg', '-v', 'error', '-y'] + [str(x) for x in a], check=True)
def dur(p): return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]))
def load(spec):
    S = json.load(open(spec)); S.setdefault('top', {'song': "BAILEY'S SAFETY SONG", 'story': S.get('title', '').upper(), 'coloring': 'COLOR WITH ME!'}[S['kind']])
    S['dir'] = f"{HOME}/factory/{S['slug']}"; os.makedirs(S['dir'], exist_ok=True); return S

# ---------- the words: sung lines, bark markers, answer cards ----------
def lines(S):
    """Sung/spoken lines in order. A line is a string ("Sit on down, (woof) stay in your seat, (woof)") or
    {"say": "Safe paws!", "card": "SAFE PAWS!", "color": "green"}. Lines starting with '#' are section names for the music prompt."""
    out = []
    for x in S.get('sung', []):
        if isinstance(x, str) and x.startswith('#'): continue
        say = x if isinstance(x, str) else x['say']
        words, barks = [], []
        for tok in say.split():
            if re.fullmatch(r'\(woofs?!?\??\)[,.!?]*', tok.lower()): barks.append(len(words)); continue
            words.append(tok)
        out.append({'text': ' '.join(words), 'words': [norm(w) for w in words if norm(w)], 'barks': barks,
                    'card': None if isinstance(x, str) else x.get('card'), 'color': None if isinstance(x, str) else x.get('color', 'green')})
    return out

def whisper(path, model=[]):
    if not model:
        from faster_whisper import WhisperModel
        model.append(WhisperModel('base', compute_type='int8'))
    seg, _ = model[0].transcribe(path, word_timestamps=True)
    return [{'w': norm(w.word), 's': w.start, 'e': w.end, 'raw': w.word.strip()} for s in seg for w in s.words if norm(w.word)]

def align(L, WS, tol=0.06):
    """Find each line in the heard words, in order (repeated choruses land on the next repeat). Letter-level
    matching, so a slurred word ("paws" heard as "pods") still lines up. Returns per line: start, end, score, bark times."""
    pos, res = 0, []
    for ln in L:
        want = ''.join(ln['words']); n = len(ln['words']); best = []
        for j in range(pos, min(len(WS), pos + 90)):
            for m in range(max(1, n - 2), n + 3):
                if j + m > len(WS): break
                sp = WS[j:j + m]; r = SequenceMatcher(None, ''.join(w['w'] for w in sp), want).ratio()
                r += 0.03 * (sp[0]['w'] == ln['words'][0]) + 0.03 * (sp[-1]['w'] == ln['words'][-1])   # clean edges win over spans with extra words
                best.append((min(1.0, r), j, m))
        if not best: res.append(None); continue
        top = max(b[0] for b in best)
        sc, j, m = min((b for b in best if b[0] >= top - tol), key=lambda b: (b[1], -b[0]))
        if sc < 0.45: res.append(None); continue
        span = WS[j:j + m]
        bk = [round(span[max(0, min(m, round(k * m / max(n, 1))) - 1)]['e'] + 0.05, 2) for k in ln['barks'] if k > 0]
        res.append({'s': span[0]['s'], 'e': span[-1]['e'], 'score': round(sc, 2), 'barks': bk}); pos = j + m
    return res

# ---------- plan: generation requests + cost ----------
def plan(S):
    A, I = [], []
    if S['kind'] == 'song':
        txt = '\n'.join((x[1:].strip() + ':') if isinstance(x, str) and x.startswith('#') else re.sub(r'\s*\(woofs?!?\??\)', '', x if isinstance(x, str) else x['say']) for x in S['sung'])
        prompt = f"{S.get('music_style', STYLE)} Lyrics, sung exactly:\n{txt}"
        for t in range(S.get('takes', 2)):
            A.append({'index': t, 'params': {'model': 'elevenlabs_music_v2_5', 'duration': S.get('duration', 38), 'prompt': prompt}})
        A.append({'index': 50, 'params': {'model': 'seed_audio', 'voice_type': 'preset', 'voice_id': EVIE, 'prompt': S['evie']}})
    if S['kind'] == 'story':
        for i, p in enumerate(S['pictures']):
            A.append({'index': 100 + i, 'params': {'model': 'seed_audio', 'voice_type': 'preset', 'voice_id': EVIE, 'prompt': p['line']}})
            I.append({'index': i, 'params': {'model': 'gpt_image_2_6', 'aspect_ratio': '9:16', 'prompt': PIC + p['prompt'],
                                             'medias': [{'value': r, 'role': 'image_references'} for r in REFS]}})
    if S['kind'] == 'coloring':
        I.append({'index': 0, 'params': {'model': 'gpt_image_2_6', 'aspect_ratio': '3:4', 'prompt': LINEART + S['picture'],
                                         'medias': [{'value': r, 'role': 'image_references'} for r in REFS]}})
        # then, once p0 exists: one more image (0.75) = the same page colored in (fetch as p0c.png); people get natural skin colors
    cost = sum(PRICE['music'] if r['params']['model'].startswith('eleven') else PRICE['voice'] for r in A) + PRICE['image'] * (len(I) + (S['kind'] == 'coloring'))
    json.dump({'audio': A, 'image': I, 'cost': round(cost, 2)}, open(f"{S['dir']}/requests.json", 'w'), indent=1)
    print(json.dumps({'slug': S['slug'], 'audio': len(A), 'image': len(I), 'cost': round(cost, 2),
                      'audio_ref': f"sandbox:~/factory/{S['slug']}/requests.json#/audio", 'image_ref': f"sandbox:~/factory/{S['slug']}/requests.json#/image"}))

def fetch(S, pairs):
    for p in pairs:
        name, url = p.split('=', 1)
        subprocess.run(['curl', '-sf', '--retry', '3', '-o', f"{S['dir']}/{name}", url], check=True); print(name, os.path.getsize(f"{S['dir']}/{name}"))

# ---------- check: listen, score, pick, trim ----------
def trim_to(path, WS, want):
    """Cut mumbles before the first expected word and after the last one (the narrator sometimes adds a few)."""
    L = [{'words': [norm(w) for w in want.split() if norm(w)], 'barks': []}]
    a = align(L, WS, tol=0)[0]
    if not a: return None, 0
    s0 = max(0, a['s'] - 0.12); e0 = a['e'] + 0.35; D = dur(path); orig = path.replace('.wav', '-orig.wav')
    if s0 > 0.4 or D - e0 > 1.2:
        if not os.path.exists(orig): os.rename(path, orig)
        sh('-ss', f'{s0:.2f}', '-to', f'{min(D, e0):.2f}', '-i', orig, '-af', 'afade=in:d=0.06', path); return a['score'], round(s0, 2)
    return a['score'], 0

def check(S):
    os.chdir(S['dir']); rep = {'slug': S['slug'], 'remake': []}
    if S['kind'] == 'song':
        L = lines(S); takes = sorted(x for x in os.listdir('.') if re.fullmatch(r'take\d+\.mp3', x)); scores = {}
        for t in takes:
            WS = whisper(t); al = align(L, WS); found = [a for a in al if a]
            inside = sum(1 for w in WS if any(a['s'] - 0.01 <= w['s'] <= a['e'] for a in found))
            extra = 1 - inside / max(1, len(WS))      # words sung that are not in the approved lines ("kids", ad-libs)
            scores[t] = round(sum(a['score'] for a in found) / max(1, len(L)) * (len(found) / max(1, len(L))) * (1 - extra), 3)
        best = max(scores, key=scores.get) if scores else None
        if best: subprocess.run(['cp', best, 'song.mp3'], check=True)
        rep.update(takes=scores, picked=best)
        ranked = sorted(scores.values(), reverse=True)
        if len(ranked) > 1 and ranked[0] < 0.7 and ranked[0] - ranked[1] < 0.15:
            rep['close_call'] = 'takes score close and low: build both (cp takeN.mp3 song.mp3) and let Joseph pick by ear'
        if not best or scores[best] < 0.6: rep['remake'].append('song (no take sings the words well enough)')
        if os.path.exists('evie.wav'):
            sc, cut = trim_to('evie.wav', whisper('evie.wav'), S['evie']); rep['evie'] = {'score': sc, 'trimmed_from': cut}
            if not sc or sc < 0.7: rep['remake'].append('evie')
    if S['kind'] == 'story':
        rep['lines'] = []
        for i, p in enumerate(S['pictures']):
            fn = f'n{i}.wav'
            if not os.path.exists(fn): rep['remake'].append(fn); continue
            sc, cut = trim_to(fn, whisper(fn), p['line']); rep['lines'].append({'n': i, 'score': sc, 'trimmed_from': cut})
            if not sc or sc < 0.7: rep['remake'].append(fn)
    json.dump(rep, open('check.json', 'w'), indent=1); print(json.dumps(rep))

# ---------- drawing ----------
def wrap(d, s, font, maxw):
    out, line = [], ''
    for w in s.split():
        t = (line + ' ' + w).strip()
        if d.textlength(t, font=font) <= maxw: line = t
        else: out.append(line); line = w
    out.append(line); return out
def box(d, text, size, y_mid=None, y_bottom=None, fill=(255, 255, 255, 240), ink=G, pad=35):
    ls = wrap(d, text, f(size), W - 180); lh = int(size * 1.22); h = len(ls) * lh + 2 * pad
    y0 = y_mid - h / 2 if y_mid is not None else y_bottom - h
    d.rounded_rectangle([60, y0, W - 60, y0 + h], 44, fill=fill)
    for i, l in enumerate(ls):
        lw = d.textlength(l, font=f(size)); d.text(((W - lw) / 2, y0 + pad + i * lh), l, font=f(size), fill=ink)
def card(name, top, big=None, title=None, answer=None, color='green', end=None, foot=None, small=None):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([60, 70, W - 60, 190], 40, fill=Y); tw = d.textlength(top, font=f(56)); d.text(((W - tw) / 2, 95), top, font=f(56), fill=G)
    if title: box(d, title, 96, y_mid=H / 2, fill=Y)
    if big: box(d, big, 72, y_bottom=H - 300)
    if small: box(d, small, 50, y_bottom=H - 120, fill=(255, 255, 255, 235), pad=28)
    if answer: box(d, answer, 130, y_mid=H / 2 + 120, fill=COLORS.get(color, COLORS['green']), ink=(255, 255, 255), pad=50)
    if end: box(d, end, 88, y_mid=H / 2, fill=Y, pad=45)
    if foot:
        fw = d.textlength(foot, font=f(44)); d.rounded_rectangle([(W - fw) / 2 - 30, H - 200, (W + fw) / 2 + 30, H - 120], 36, fill=Y); d.text(((W - fw) / 2, H - 190), foot, font=f(44), fill=G)
    im.save(name)
def overlay(bg, layers, T, out):
    ins = ['-i', bg] + sum([['-i', p] for p, a, b in layers], []); fc = ''; last = '0:v'
    for i, (p, a, b) in enumerate(layers):
        fc += f"{';' if fc else ''}[{last}][{i + 1}:v]overlay=0:0:enable='between(t,{a:.2f},{b:.2f})'[v{i}]"; last = f'v{i}'
    sh(*ins, '-filter_complex', fc, '-map', f'[{last}]', '-c:v', 'libx264', '-crf', '19', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-t', f'{T:.2f}', out)
def mux(v, a, out): sh('-i', v, '-i', a, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out)
def footage(T, seed, out):
    lst = []
    for q in range(int(T // 4) + 1):
        sh('-ss', POOL[(q + seed) % len(POOL)], '-t', 4, '-i', TRAILER, '-vf', 'scale=1080:1920,setsar=1,fps=30', '-an', '-c:v', 'libx264', '-crf', 19, '-preset', 'fast', '-pix_fmt', 'yuv420p', f'w/b{q}.mp4')
        lst.append(f"file 'b{q}.mp4'")
    open('w/l.txt', 'w').write('\n'.join(lst) + '\n'); sh('-f', 'concat', '-safe', 0, '-i', 'w/l.txt', '-t', f'{T:.2f}', '-c', 'copy', out)

# ---------- templates ----------
def build_song(S):
    L = lines(S); al = align(L, whisper('song.mp3')); SD = dur('song.mp3'); ED = dur('evie.wav'); T = SD + 0.4 + ED + 1.6; top = S['top']
    hit = [(l, a) for l, a in zip(L, al) if a]; lay = []; card('w/plain.png', top); lay.append(('w/plain.png', 0, T))
    if hit and hit[0][1]['s'] > 1.5: card('w/title.png', top, title=S['title']); lay.append(('w/title.png', 0, hit[0][1]['s'] - 0.15))
    for i, (l, a) in enumerate(hit):
        nxt = hit[i + 1][1]['s'] if i + 1 < len(hit) else SD
        if l['card']: card(f'w/c{i}.png', top, answer=l['card'], color=l['color']); lay.append((f'w/c{i}.png', a['s'] - 0.1, nxt - 0.15)); continue
        nl = next((h[1]['s'] for h in hit[i + 1:] if not h[0]['card']), SD)          # a question stays up under its answer card
        b = nl - 0.15 if i + 1 < len(hit) and hit[i + 1][0]['card'] else min(nxt - 0.15, a['e'] + 1.5)
        card(f'w/c{i}.png', top, big=l['text']); lay.append((f'w/c{i}.png', max(0, a['s'] - 0.15), b))
    card('w/end.png', top, end=S.get('end_card', 'Sing it with a grown-up!'), foot=FOOT); lay.append(('w/end.png', SD, T))
    footage(T, S.get('seed', 0), 'w/bg.mp4'); overlay('w/bg.mp4', lay, T, 'w/v.mp4')
    barks = [t for a in al if a for t in a['barks']] if os.path.exists('bark.mp3') else []
    ai = ['-i', 'song.mp3', '-i', 'evie.wav'] + sum([['-i', 'bark.mp3'] for _ in barks], [])
    af = f'[0:a]aresample=48000,afade=out:st={SD - 1.5:.2f}:d=1.5[s];[1:a]aresample=48000,adelay={int((SD + 0.4) * 1000)}|{int((SD + 0.4) * 1000)},volume=1.6[e]'; mix = '[s][e]'
    for i, t in enumerate(barks):
        af += f';[{i + 2}:a]aresample=48000,volume=0.55,adelay={int(t * 1000)}|{int(t * 1000)}[k{i}]'; mix += f'[k{i}]'
    af += f';{mix}amix=inputs={2 + len(barks)}:normalize=0,loudnorm=I=-16:TP=-1.5,apad[a]'   # apad: the end card keeps its full time
    sh(*ai, '-filter_complex', af, '-map', '[a]', '-t', f'{T:.2f}', '-c:a', 'pcm_s16le', 'w/a.wav'); mux('w/v.mp4', 'w/a.wav', 'out.mp4')
    return {'length': round(T, 1), 'lines_found': f'{len(hit)}/{len(L)}', 'missing': [l['text'] for l, a in zip(L, al) if not a],
            'cues': [(round(a['s'], 1), a['score'], l['card'] or l['text']) for l, a in hit], 'barks': barks}

def build_story(S):
    top = S['top']; P = S['pictures']; GAP, XF, END = 0.7, 0.5, 4.5; starts, t = [], 0.6
    for i in range(len(P)): starts.append(t); t += dur(f'n{i}.wav') + GAP
    T = t + END; bounds = starts[1:] + [t]
    for i in range(len(P)):
        D = bounds[i] - (starts[i] if i else 0) + XF + (END if i == len(P) - 1 else 0); fr = int(D * 30) + 1
        sh('-i', f'p{i}.png', '-vf', f"scale=1620:-2,crop=1620:2880,zoompan=z='1+0.08*on/{fr}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={fr}:s=1080x1920:fps=30,setsar=1",
           '-t', f'{D:.2f}', '-c:v', 'libx264', '-crf', 18, '-preset', 'fast', '-pix_fmt', 'yuv420p', f'w/p{i}.mp4')
    ins = sum([['-i', f'w/p{i}.mp4'] for i in range(len(P))], []); fc = ''; last = '0:v'
    for i in range(1, len(P)):
        fc += f"{';' if fc else ''}[{last}][{i}:v]xfade=transition=fade:duration={XF}:offset={starts[i] - XF / 2:.2f}[x{i}]"; last = f'x{i}'
    sh(*ins, '-filter_complex', fc, '-map', f'[{last}]', '-t', f'{T:.2f}', '-c:v', 'libx264', '-crf', 18, '-preset', 'fast', '-pix_fmt', 'yuv420p', 'w/bg.mp4')
    lay = []; card('w/plain.png', top); lay.append(('w/plain.png', 0, T))
    for i, p in enumerate(P):
        card(f'w/n{i}.png', top, small=p.get('card', p['line'])); lay.append((f'w/n{i}.png', starts[i] - 0.1, bounds[i] - GAP + 0.3))
    card('w/end.png', top, end=S.get('end_card', 'The end!'), foot=FOOT); lay.append(('w/end.png', t + 0.2, T))
    overlay('w/bg.mp4', lay, T, 'w/v.mp4')
    ai = sum([['-i', f'n{i}.wav'] for i in range(len(P))], []) + ['-stream_loop', '-1', '-i', BED]; k = len(P)
    af = ''.join(f'[{i}:a]aresample=48000,adelay={int(starts[i] * 1000)}|{int(starts[i] * 1000)}[n{i}];' for i in range(k))
    af += f'[{k}:a]aresample=48000,volume={S.get("bed_volume", 0.16)},afade=out:st={T - 2:.2f}:d=2[m];' + ''.join(f'[n{i}]' for i in range(k)) + f'[m]amix=inputs={k + 1}:normalize=0,loudnorm=I=-16:TP=-1.5[a]'
    sh(*ai, '-filter_complex', af, '-map', '[a]', '-t', f'{T:.2f}', '-c:a', 'pcm_s16le', 'w/a.wav'); mux('w/v.mp4', 'w/a.wav', 'out.mp4')
    return {'length': round(T, 1), 'picture_starts': [round(x, 1) for x in starts]}

def build_coloring(S):
    os.makedirs('w/h', exist_ok=True)
    env = dict(os.environ, **({'REF': 'p0c.png'} if os.path.exists('p0c.png') else {}))   # p0c.png = full-color version (natural skin colors)
    subprocess.run(['python3', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'autocolor.py'), 'p0.png', 'w/h'], check=True, env=env)
    FPS, DUR = 24, 21.0; ST = [2.0, 5.0, 8.0, 11.0]; TT, TU = 14.0, 17.5; PW = 900; PH = int(PW * 1608 / 1200)
    Ls = [Image.open('w/h/L_base.png').convert('RGB')] + [Image.open(f'w/h/L{i}.png').convert('RGB') for i in range(4)]
    Ls = [x.resize((PW, PH), Image.LANCZOS) for x in Ls]
    def page_at(t):
        for i, s in enumerate(ST):
            if t < s: return Ls[i]
            if t < s + 0.7: return Image.blend(Ls[i], Ls[i + 1], (t - s) / 0.7)
        return Ls[-1]
    def ct(d, y, s, n, fill): w = d.textlength(s, font=f(n)); d.text(((W - w) / 2, y), s, font=f(n), fill=fill)
    os.makedirs('w/hf', exist_ok=True)
    for k in range(int(DUR * FPS)):
        t = k / FPS; im = Image.new('RGB', (W, H), (46, 125, 50)); d = ImageDraw.Draw(im)
        ct(d, 70, S['top'], 84, Y); ct(d, 180, S.get('subtitle', S['title']), 54, (255, 255, 255))
        x0 = (W - PW) // 2; y0 = 300
        d.rounded_rectangle([x0 - 12, y0 - 12, x0 + PW + 12, y0 + PH + 12], 24, fill=(255, 255, 255)); im.paste(page_at(t), (x0, y0)); yb = y0 + PH + 50
        if t < TT: ct(d, yb, 'Watch it fill with color!', 52, (255, 255, 255))
        elif t < TU: s = min(1, (t - TT) / 0.4); ct(d, yb - 10, 'Grab your crayons!', int(84 * (0.6 + 0.4 * s)), Y)
        else:
            fw = d.textlength(FOOT, font=f(52)); d.rounded_rectangle([(W - fw) / 2 - 34, yb - 10, (W + fw) / 2 + 34, yb + 84], 42, fill=Y); ct(d, yb + 6, FOOT, 52, G)
        im.save(f'w/hf/{k:04d}.jpg', quality=90)
    sh('-framerate', FPS, '-i', 'w/hf/%04d.jpg', '-stream_loop', -1, '-i', BED, '-filter_complex', f'[1:a]volume=0.8,afade=out:st={DUR - 2}:d=2,loudnorm=I=-16:TP=-1.5[a]',
       '-map', '0:v', '-map', '[a]', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', 20, '-c:a', 'aac', '-b:a', '160k', '-t', DUR, '-movflags', '+faststart', 'out.mp4')
    return {'length': DUR}

def build(S):
    os.chdir(S['dir']); os.makedirs('w', exist_ok=True)
    r = {'song': build_song, 'story': build_story, 'coloring': build_coloring}[S['kind']](S)
    json.dump(r, open('build.json', 'w'), indent=1); print(json.dumps(r))

def qa(S):
    os.chdir(S['dir']); T = dur('out.mp4'); sheet = Image.new('RGB', (4 * 270, 2 * 480), 'white')
    for i in range(8):
        sh('-ss', f'{T * (i + 0.5) / 8:.2f}', '-i', 'out.mp4', '-frames:v', 1, '-vf', 'scale=270:480', f'w/q{i}.jpg')
        sheet.paste(Image.open(f'w/q{i}.jpg'), ((i % 4) * 270, (i // 4) * 480))
    sheet.save('qa.jpg', quality=70)
    lo = subprocess.run(['ffmpeg', '-hide_banner', '-i', 'out.mp4', '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    lufs = re.findall(r'I:\s+(-?[\d.]+) LUFS', lo)
    v = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'json', 'out.mp4']))['streams'][0]
    b = json.load(open('build.json')) if os.path.exists('build.json') else {}
    problems = [p for p, bad in [('longer than 3 minutes', T > 180), ('not 1080x1920', (v['width'], v['height']) != (1080, 1920)),
                                 ('too quiet/loud', not lufs or abs(float(lufs[-1]) + 16) > 2), ('song lines missing', bool(b.get('missing')))] if bad]
    r = {'slug': S['slug'], 'length': round(T, 1), 'lufs': lufs[-1] if lufs else None, 'size_mb': round(os.path.getsize('out.mp4') / 1e6, 1),
         'problems': problems, 'sheet': f"~/factory/{S['slug']}/qa.jpg"}
    json.dump(r, open('qa.json', 'w'), indent=1); print(json.dumps(r))

if __name__ == '__main__':
    cmd, spec = sys.argv[1], sys.argv[2]; S = load(spec)
    {'plan': lambda: plan(S), 'fetch': lambda: fetch(S, sys.argv[3:]), 'check': lambda: check(S), 'build': lambda: build(S), 'qa': lambda: qa(S)}[cmd]()
