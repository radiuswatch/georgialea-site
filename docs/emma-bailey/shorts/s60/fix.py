# Sandbox: for each n*.json, cut immediate repeats (same 2-8 word run twice) and gaps > 1.2 s -> c*.wav + c*.json.
# Garbled speech that Whisper transcribes as nonsense is NOT caught: read tx.log and remake those lines.
import json, sys, re, subprocess, glob, os
norm = lambda w: re.sub(r'[^a-z]', '', w.lower())
for jf in sorted(glob.glob(os.path.expanduser('~/s60/n*.json')), key=lambda p: int(re.findall(r'\d+', os.path.basename(p))[0])):
    n = os.path.basename(jf)[1:-5]; W = json.load(open(jf)); cuts = []
    i = 0
    while i < len(W):
        hit = False
        for L in range(8, 1, -1):
            if i + 2 * L <= len(W) and [norm(x['w']) for x in W[i:i+L]] == [norm(x['w']) for x in W[i+L:i+2*L]]:
                cuts.append((W[i]['s'], W[i+L]['s'], 'repeat:' + ' '.join(x['w'].strip() for x in W[i:i+L]))); i += L; hit = True; break
        if not hit: i += 1
    for a, b in zip(W, W[1:]):
        if b['s'] - a['e'] > 1.2: cuts.append((a['e'] + 0.3, b['s'] - 0.2, 'gap %.1f' % (b['s'] - a['e'])))
    if W and W[0]['s'] > 0.6: cuts.append((0, W[0]['s'] - 0.25, 'lead'))
    cuts.sort()
    keep, t = [], 0.0
    for a, b, _ in cuts:
        if a > t: keep.append((t, a))
        t = max(t, b)
    keep.append((t, 999))
    expr = '+'.join(f'between(t,{a},{b})' for a, b in keep)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'n{n}.wav', '-af', f"aselect='{expr}',asetpts=N/SR/TB", f'c{n}.wav'], cwd=os.path.expanduser('~/s60'), check=True)
    def mp(t):
        acc = 0.0
        for a, b in keep:
            if t < a: return acc
            if t <= b: return acc + t - a
            acc += b - a
        return acc
    C = [dict(w=x['w'], s=round(mp(x['s']), 2), e=round(mp(x['e']), 2)) for x in W if not any(a <= x['s'] < b for a, b, _ in cuts)]
    json.dump(C, open(os.path.expanduser(f'~/s60/c{n}.json'), 'w'))
    if cuts: print(n, [c[2] for c in cuts])
