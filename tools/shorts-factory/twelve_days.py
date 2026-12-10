# Emma & Bailey's 12 Days of Christmas (Joseph 2026-12-10: "Let's do Emma and Bailey 12 days of Christmas", "Go 61 credits").
# One 12-verse song -> 12 Shorts: Day N = verse N over picture N.
# Runs in the Higgsfield sandbox next to factory.py (it reuses its word timing, cards and checks).
#   python3 twelve_days.py plan  SPEC   -> requests.json (2 song takes, 12 Evie lines, 12 pictures)
#   python3 twelve_days.py check SPEC   -> picks the take that sings the most verses cleanly, finds every verse, trims Evie
#   python3 twelve_days.py build SPEC [N ...] -> day01.mp4 .. day12.mp4
#   python3 twelve_days.py qa    SPEC   -> qa-dayNN.jpg + qa.json
#   Slow version (used): plan-slow -> one 30 s song per day; check-slow -> best take per day + words heard; build-slow [N ...]
# Work folder ~/factory/twelve-days-of-christmas/: take0.mp3 take1.mp3, e0.wav..e11.wav, p0.png..p11.png, bark.mp3.
import json, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import factory as F
from PIL import Image

PARTS = 3      # one 12-verse request failed (2026-12-10, too long): the song is made in 3 parts of 4 verses (take{t}_p{k}.mp3)
def plan(S):
    A = []
    for k in range(PARTS):
        part = S['sung'][k * 20:(k + 1) * 20]      # 5 entries per verse (label + 4 lines), 4 verses per part
        txt = '\n'.join((x[1:].strip() + ':') if x.startswith('#') else re.sub(r'\s*\(woofs?!?\??\)\s*', '', x) for x in part)
        prompt = f"{S['music_style']} Lyrics, sung exactly:\n{txt}"
        A += [{'index': 10 * k + t, 'params': {'model': 'elevenlabs_music_v2_5', 'duration': round(S['duration'] / PARTS), 'prompt': prompt}} for t in range(S['takes'])]
    A += [{'index': 50 + i, 'params': {'model': 'seed_audio', 'voice_type': 'preset', 'voice_id': F.EVIE, 'prompt': e}} for i, e in enumerate(S['evie'])]
    I = [{'index': i, 'params': {'model': 'gpt_image_2_6', 'aspect_ratio': '9:16', 'prompt': F.PIC + p,
                                 'medias': [{'value': r, 'role': 'image_references'} for r in F.REFS]}} for i, p in enumerate(S['scenes'])]
    json.dump({'audio': A, 'image': I}, open(f"{S['dir']}/requests.json", 'w'), indent=1)
    print(json.dumps({'audio': len(A), 'image': len(I), 'audio_ref': f"sandbox:~/factory/{S['slug']}/requests.json#/audio",
                      'image_ref': f"sandbox:~/factory/{S['slug']}/requests.json#/image"}))

def verses(L, al, SD):
    """Start/end of each verse (4 lines each). A line the singer slurred is filled in from its neighbours."""
    V = []
    for k in range(12):
        a = [al[4 * k + j] for j in range(4)]
        s = next((x['s'] for x in a if x), None); e = next((x['e'] for x in reversed(a) if x), None)
        V.append({'s': s, 'e': e, 'found': sum(1 for x in a if x)})
    for k, v in enumerate(V):     # fill gaps
        if v['s'] is None: v['s'] = V[k - 1]['e'] + 0.3 if k and V[k - 1]['e'] else 0
        if v['e'] is None: v['e'] = next((V[j]['s'] for j in range(k + 1, 12) if V[j]['s']), SD) - 0.3
    return V

# Song pieces in order: (file tag, verses in it). Parts 2 and 3 were sung slower, so only 3 verses fit in 56 s; verses 8 and
# 12 were made as separate 20 s clips (take0_x7.mp3, take0_x11.mp3). Each piece is cut after its last verse.
PIECES = [('p0', [0, 1, 2, 3]), ('p1', [4, 5, 6]), ('x7', [7]), ('p2', [8, 9, 10]), ('x11', [11])]
def check(S):
    os.chdir(S['dir']); L = F.lines(S); rep = {'remake': [], 'pieces': []}; cuts = []
    for tag, vs in PIECES:
        Lk = [L[4 * v + j] for v in vs for j in range(4)]; scores, found, ends = {}, {}, {}
        for t in sorted(x for x in os.listdir('.') if re.fullmatch(rf'take\d+_{tag}\.mp3', x)):
            WS = F.whisper(t); al = F.align(Lk, WS); hit = [a for a in al if a]
            inside = sum(1 for w in WS if any(a['s'] - 0.01 <= w['s'] <= a['e'] for a in hit)); extra = 1 - inside / max(1, len(WS))
            scores[t] = round(sum(a['score'] for a in hit) / len(Lk) * (len(hit) / len(Lk)) * (1 - extra), 3)
            found[t] = [sum(1 for j in range(4) if al[4 * i + j]) for i in range(len(vs))]; ends[t] = hit[-1]['e'] if hit else 0
        if not scores: rep['remake'].append(f'{tag}: no take yet (days {[v + 1 for v in vs]} not built)'); continue
        best = max(scores, key=scores.get); end = min(F.dur(best), ends[best] + 1.2); cuts.append((best, end))
        rep['pieces'].append({'tag': tag, 'takes': scores, 'picked': best, 'cut_at': round(end, 1), 'lines_found_per_verse': found[best]})
        if min(found[best]) < 3: rep['remake'].append(f'{tag}: verses with lines missing {[vs[i] + 1 for i, n in enumerate(found[best]) if n < 3]}')
    # whole song = the picked pieces, each cut after its last verse (short fade), 0.3 s apart
    fc = ''.join(f'[{i}:a]atrim=0:{e:.2f},aresample=48000,afade=out:st={e - 0.6:.2f}:d=0.6,apad=pad_dur=0.3[p{i}];' for i, (t, e) in enumerate(cuts))
    F.sh(*sum([['-i', t] for t, e in cuts], []), '-filter_complex', fc + ''.join(f'[p{i}]' for i in range(len(cuts))) + f'concat=n={len(cuts)}:v=0:a=1[a]',
         '-map', '[a]', '-c:a', 'libmp3lame', '-b:a', '192k', 'song.mp3')
    if os.path.exists('align.json'): os.remove('align.json')
    rep['evie'] = []
    for i, e in enumerate(S['evie']):
        sc, cut = F.trim_to(f'e{i}.wav', F.whisper(f'e{i}.wav'), e); rep['evie'].append(sc)
        if not sc or sc < 0.7: rep['remake'].append(f'e{i}')
    json.dump(rep, open('check.json', 'w'), indent=1); print(json.dumps(rep))

def bg(pics, T, out):
    """Pictures with a slow zoom; pics = [(index, start)] in output time; crossfades between them."""
    XF = 0.5; parts = []
    for n, (i, s) in enumerate(pics):
        e = pics[n + 1][1] if n + 1 < len(pics) else T; D = e - s + XF; fr = int(D * 30) + 1
        F.sh('-i', f'p{i}.png', '-vf', f"scale=1620:-2,crop=1620:2880,zoompan=z='1+0.08*on/{fr}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={fr}:s=1080x1920:fps=30,setsar=1",
             '-t', f'{D:.2f}', '-c:v', 'libx264', '-crf', 18, '-preset', 'fast', '-pix_fmt', 'yuv420p', f'w/bp{n}.mp4'); parts.append(f'w/bp{n}.mp4')
    if len(parts) == 1: F.sh('-i', parts[0], '-t', f'{T:.2f}', '-c', 'copy', out); return
    ins = sum([['-i', p] for p in parts], []); fc = ''; last = '0:v'
    for n in range(1, len(parts)):
        fc += f"{';' if fc else ''}[{last}][{n}:v]xfade=transition=fade:duration={XF}:offset={pics[n][1] - XF / 2:.2f}[x{n}]"; last = f'x{n}'
    F.sh(*ins, '-filter_complex', fc, '-map', f'[{last}]', '-t', f'{T:.2f}', '-c:v', 'libx264', '-crf', 18, '-preset', 'fast', '-pix_fmt', 'yuv420p', out)

def build_day(S, N, L, al, V, SD, song='song.mp3', ab=None):
    k = N - 1; top = S['top']
    # every day = its own verse (the whole joined song is over 3 minutes, too long for a Short)
    if ab: a, b = ab
    else:
        a = max(0.0 if k == 0 else V[k - 1]['e'] + 0.15, V[k]['s'] - (1.0 if k == 0 else 0.45))
        b = min(V[k + 1]['s'] - 0.15, V[k]['e'] + 0.8) if k < 11 else min(SD, V[k]['e'] + 0.8)
    pics = [(k, 0.0)]; idx = range(4 * k, 4 * k + 4); end = S['evie'][k] if k < 11 else 'Merry Christmas!'
    SEG = b - a; ED = F.dur(f'e{k}.wav'); T = SEG + 0.4 + ED + 1.8
    FS = SEG - 0.7
    if ab:      # slow version: the fade starts only after the last sung word, never on it
        last = max(al[i]['e'] for i in range(4 * k, 4 * k + 4) if al[i]) - a; FS = min(SEG - 0.3, max(SEG - 1.2, last + 0.15))
    F.sh('-ss', f'{a:.2f}', '-to', f'{b:.2f}', '-i', song, '-af', f'afade=in:d=0.25,afade=out:st={FS:.2f}:d={SEG - FS:.2f}', f'w/seg{N}.wav')
    lay = []; F.card(f'w/plain{N}.png', top); lay.append((f'w/plain{N}.png', 0, T))
    F.card(f'w/day{N}.png', top, title=f'DAY {N}'); first = al[idx[0]]['s'] - a if al[idx[0]] else 1.5
    lay.append((f'w/day{N}.png', 0, max(1.2, min(first - 0.1, 2.5))))
    hit = [(i, al[i]) for i in idx if al[i]]
    for n, (i, x) in enumerate(hit):
        nxt = hit[n + 1][1]['s'] - a if n + 1 < len(hit) else SEG
        F.card(f'w/l{N}_{i}.png', top, big=L[i]['text']); lay.append((f'w/l{N}_{i}.png', max(0, x['s'] - a - 0.15), min(nxt - 0.15, x['e'] - a + 1.5)))
    F.card(f'w/end{N}.png', top, end=end, foot=F.FOOT); lay.append((f'w/end{N}.png', SEG, T))
    bg([(p, max(0.0, s - a)) for p, s in pics], T, f'w/bg{N}.mp4'); F.overlay(f'w/bg{N}.mp4', lay, T, f'w/v{N}.mp4')
    bk = f'bark{N:02d}.mp3'     # one licensed Epidemic download per video
    barks = [round(al[i]['s'] - a - 0.45, 2) for i in idx if al[i] and L[i]['barks'] == [0]] if os.path.exists(bk) else []   # the (woof) sits before "Wag"
    ai = ['-i', f'w/seg{N}.wav', '-i', f'e{k}.wav'] + sum([['-i', bk] for _ in barks], [])
    af = f'[0:a]aresample=48000[s];[1:a]aresample=48000,adelay={int((SEG + 0.4) * 1000)}|{int((SEG + 0.4) * 1000)},volume=1.6[e]'; mix = '[s][e]'
    for j, t in enumerate(barks):
        af += f';[{j + 2}:a]aresample=48000,volume=0.5,adelay={int(max(0, t) * 1000)}|{int(max(0, t) * 1000)}[k{j}]'; mix += f'[k{j}]'
    af += f';{mix}amix=inputs={2 + len(barks)}:normalize=0,loudnorm=I=-16:TP=-1.5,apad[a]'
    F.sh(*ai, '-filter_complex', af, '-map', '[a]', '-t', f'{T:.2f}', '-c:a', 'pcm_s16le', f'w/a{N}.wav'); F.mux(f'w/v{N}.mp4', f'w/a{N}.wav', f'day{N:02d}.mp4')
    return {'day': N, 'from': round(a, 1), 'to': round(b, 1), 'length': round(T, 1), 'lines_found': f'{len(hit)}/{len(idx)}',
            'missing': [L[i]['text'] for i in idx if not al[i]], 'barks': barks}

def build(S, days):
    os.chdir(S['dir']); os.makedirs('w', exist_ok=True); L = F.lines(S); SD = F.dur('song.mp3')
    if os.path.exists('align.json'): al = json.load(open('align.json'))
    else:      # time the words piece by piece (one pass over the whole 3-minute song drifted near the end), then shift
        al = [None] * len(L); off = 0.0
        for pc in json.load(open('check.json'))['pieces']:
            vs = dict(PIECES)[pc['tag']]; ids = [4 * v + j for v in vs for j in range(4)]
            for i, x in zip(ids, F.align([L[i] for i in ids], F.whisper(pc['picked']))):
                if x and x['s'] < pc['cut_at']: al[i] = {**x, 's': x['s'] + off, 'e': x['e'] + off, 'barks': [t + off for t in x['barks']]}
            off += pc['cut_at'] + 0.3
    json.dump(al, open('align.json', 'w')); V = verses(L, al, SD)
    made = {v for tag, vs in PIECES for v in vs if any(re.fullmatch(rf'take\d+_{tag}\.mp3', x) for x in os.listdir('.'))}
    r = [build_day(S, N, L, al, V, SD) for N in days if N - 1 in made]
    old = {x['day']: x for x in json.load(open('build.json'))} if os.path.exists('build.json') else {}
    old.update({x['day']: x for x in r}); json.dump(sorted(old.values(), key=lambda x: x['day']), open('build.json', 'w'), indent=1); print(json.dumps(r))

def qa(S):
    os.chdir(S['dir']); out = []
    for N in range(1, 13):
        p = f'day{N:02d}.mp4'
        if not os.path.exists(p): continue
        T = F.dur(p); sheet = Image.new('RGB', (4 * 270, 2 * 480), 'white')
        for i in range(8):
            F.sh('-ss', f'{T * (i + 0.5) / 8:.2f}', '-i', p, '-frames:v', 1, '-vf', 'scale=270:480', f'w/q{i}.jpg'); sheet.paste(Image.open(f'w/q{i}.jpg'), ((i % 4) * 270, (i // 4) * 480))
        sheet.save(f'qa-day{N:02d}.jpg', quality=70)
        lo = subprocess.run(['ffmpeg', '-hide_banner', '-i', p, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr; lufs = re.findall(r'I:\s+(-?[\d.]+) LUFS', lo)
        b = {x['day']: x for x in json.load(open('build.json'))}.get(N, {})
        probs = [m for m, bad in [('longer than 3 minutes', T > 180), ('too quiet/loud', not lufs or abs(float(lufs[-1]) + 16) > 2), ('song lines missing', bool(b.get('missing')))] if bad]
        out.append({'day': N, 'length': round(T, 1), 'lufs': lufs[-1] if lufs else None, 'mb': round(os.path.getsize(p) / 1e6, 1), 'problems': probs})
    json.dump(out, open('qa.json', 'w'), indent=1); print(json.dumps(out))

# ---- Slow version (Joseph 2026-12-10: "some aren't clear they seem to be rushed like the third day it cuts off at the end",
# "If it has be a bit longer and slower that's ok", "Go 105 credits"). Four verses in 56 s were too fast (about 3 s a line) and
# verse 3 ran straight into verse 4, so its last word was cut. Now every day is its own slower 30 s song (v{k:02d}_t{t}.mp3),
# so each Short ends on its own last note and nothing is cut.
def plan_slow(S):
    A = []
    for k in range(12):
        txt = '\n'.join(re.sub(r'\s*\(woofs?!?\??\)\s*', '', x) for x in S['sung'][5 * k + 1:5 * k + 5])
        A += [{'index': 100 + 10 * k + t, 'name': f'v{k:02d}_t{t}.mp3', 'params': {'model': 'elevenlabs_music_v2_5', 'duration': S['slow']['duration'],
               'prompt': f"{S['slow']['music_style']} Lyrics, sung exactly:\n{txt}"}} for t in range(S['takes'])]
    json.dump(A, open(f"{S['dir']}/requests-slow.json", 'w'), indent=1); print(json.dumps({'audio': len(A), 'ref': f"sandbox:~/factory/{S['slug']}/requests-slow.json"}))

PICK = {3: 'v02_t0.mp3', 4: 'v03_t0.mp3', 7: 'v06_t1.mp3', 9: 'v08_t0.mp3', 11: 'v10_t0.mp3', 12: 'v11_t0.mp3'}   # takes a closer listen heard word-perfect (2026-12-10)
def check_slow(S):
    os.chdir(S['dir']); L = F.lines(S); rep = []
    for k in range(12):
        Lk = L[4 * k:4 * k + 4]; takes = []
        for t in sorted(x for x in os.listdir('.') if re.fullmatch(rf'v{k:02d}_t\d+\.mp3', x)):
            WS = F.whisper(t); al = F.align(Lk, WS); hit = [a for a in al if a]
            inside = sum(1 for w in WS if any(a['s'] - 0.01 <= w['s'] <= a['e'] for a in hit)); extra = 1 - inside / max(1, len(WS))
            sc = round(sum(a['score'] for a in hit) / 4 * (len(hit) / 4) * (1 - extra), 3)
            r = {'day': k + 1, 'file': t, 'score': sc, 'found': len(hit), 'al': al, 'dur': round(F.dur(t), 2),
                 'heard': ' '.join(w['raw'] for w in WS), 'secs_per_line': round((hit[-1]['e'] - hit[0]['s']) / 4, 2) if hit else None,
                 'next': next((w['s'] for w in WS if hit and w['s'] > hit[-1]['e'] + 0.05), None)}   # singer starting over after the verse
            takes.append(r)
        best = next((r for r in takes if r['file'] == PICK.get(k + 1)), max(takes, key=lambda r: r['score'], default=None))
        rep.append(best or {'day': k + 1, 'file': None, 'score': 0, 'found': 0})
    json.dump(rep, open('check-slow.json', 'w'), indent=1)
    print(json.dumps([{x: r.get(x) for x in ('day', 'file', 'score', 'found', 'secs_per_line', 'dur', 'heard')} for r in rep], indent=0))

def build_slow(S, days):
    os.chdir(S['dir']); os.makedirs('w', exist_ok=True); L = F.lines(S); C = {r['day']: r for r in json.load(open('check-slow.json'))}; out = []
    for N in days:
        r = C.get(N)
        if not r or not r['file']: continue
        al = [None] * len(L); al[4 * (N - 1):4 * N] = r['al']; hit = [x for x in r['al'] if x]
        a = max(0.0, hit[0]['s'] - 1.0); b = min(r['dur'], hit[-1]['e'] + 2.5)     # let the last note ring, then fade
        if r.get('next'): b = min(b, r['next'] - 0.25)                              # ...but stop before the singer starts over
        out.append(build_day(S, N, L, al, None, r['dur'], song=r['file'], ab=(a, b)))
    old = {x['day']: x for x in json.load(open('build.json'))} if os.path.exists('build.json') else {}
    old.update({x['day']: x for x in out}); json.dump(sorted(old.values(), key=lambda x: x['day']), open('build.json', 'w'), indent=1); print(json.dumps(out))

if __name__ == '__main__':
    cmd, spec = sys.argv[1], sys.argv[2]; S = json.load(open(spec)); S['dir'] = f"{F.HOME}/factory/{S['slug']}"; os.makedirs(S['dir'], exist_ok=True)
    {'plan': lambda: plan(S), 'check': lambda: check(S), 'qa': lambda: qa(S), 'plan-slow': lambda: plan_slow(S), 'check-slow': lambda: check_slow(S),
     'build-slow': lambda: build_slow(S, [int(x) for x in sys.argv[3:]] or list(range(1, 13))),
     'build': lambda: build(S, [int(x) for x in sys.argv[3:]] or list(range(1, 13)))}[cmd]()
