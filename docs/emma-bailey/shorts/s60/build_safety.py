# Sandbox: python3 build_safety.py DAY1 DAY2 ... -> ~/s60/b/s{2*day:03d}-safety-{slug}.mp4
# Needs ~/safe3/lib.py (= ../safety/lib.py), ~/ytad/trailer.mp4, ~/s60/spec-15-60.json, ~/s60/c{n}.wav/json (n = 2*index+1).
import json, subprocess, os, math, re, sys
os.chdir(os.path.expanduser('~/s60/b'))
exec(open(os.path.expanduser('~/safe3/lib.py')).read())
TOP = "BAILEY'S SAFETY TIP"; FOOT = 'Subscribe: @Coloryourdog'
POOL = [75, 64, 87, 93, 97, 33, 36, 68, 72, 84, 90, 95, 100]
SPEC = json.load(open('../spec-15-60.json'))
norm = lambda w: re.sub(r'[^a-z]', '', w.lower())
def dur(f): return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]))
for d in map(int, sys.argv[1:]):
    i = [s['day'] for s in SPEC].index(d); s = SPEC[i]; n = 2 * i + 1
    wav = f'../c{n}.wav'; TW = json.load(open(f'../c{n}.json')); D = dur(wav) + 0.9
    starts, pos = [], 0
    for sent, _ in s['tip_parts']:   # card starts at the first two words of its sentence
        fw = [norm(x) for x in sent.split()[:2]]; t = None
        for k in range(pos, len(TW) - 1):
            if [norm(TW[k]['w']), norm(TW[k + 1]['w'])] == fw: t = TW[k]['s']; pos = k + 1; break
        starts.append(t)
    starts[0] = 0.0
    for k in range(1, len(starts)):
        if starts[k] is None or starts[k] <= starts[k - 1]: starts[k] = starts[k - 1] + (D - starts[k - 1]) / (len(starts) - k + 1)
    parts = s['tip_parts']; segs = []; kk = d * 3
    for j, (sent, txt) in enumerate(parts):
        nb = None if j == 0 else ('F' if j == len(parts) - 1 else str(j))
        t0 = starts[j]; t1 = starts[j + 1] if j + 1 < len(parts) else D
        card(f'c{j}', TOP, txt, None if nb in (None, 'F') else nb, FOOT if nb == 'F' else None)
        pieces = max(1, math.ceil((t1 - t0) / 4.0))
        for p in range(pieces): segs.append((f'c{j}.png', (t1 - t0) / pieces, POOL[kk % len(POOL)])); kk += 1
    L = []
    for q, (png, du, st) in enumerate(segs):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(st), '-t', '%.3f' % du, '-i', os.path.expanduser('~/ytad/trailer.mp4'), '-i', png, '-filter_complex', '[0:v]scale=1080:1920,setsar=1,fps=24[v];[v][1:v]overlay=0:0', '-an', '-c:v', 'libx264', '-crf', '19', '-preset', 'fast', '-pix_fmt', 'yuv420p', f'x{q}.mp4'], check=True); L.append(f"file 'x{q}.mp4'")
    open('l.txt', 'w').write('\n'.join(L) + '\n')
    slug = re.sub(r'[^a-z0-9]+', '-', s['tip_title'].lower()).strip('-')[:40]
    out = f's{2*d:03d}-safety-{slug}.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', 'l.txt', '-i', wav, '-c:v', 'copy', '-af', 'apad', '-c:a', 'aac', '-b:a', '160k', '-t', '%.2f' % D, '-movflags', '+faststart', out], check=True)
    print(out, '%.1f' % D, [round(x, 1) for x in starts], flush=True)
print('DONE')
