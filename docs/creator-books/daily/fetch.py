# python3 fetch.py days/dNN-jobs.tsv W YYYYMMDD HHMMSS [span seconds, default 900]
# Downloads each job's PNG into W/raw/<index>.png without polling: Higgsfield results live at
# hf_<date>_<HHMMSS>_<job>.png, where HHMMSS (UTC) is shortly after submission, so try every second from HHMMSS on.
# Prints the indexes it could not find (still rendering or failed: check those with jobs_wait).
import sys, os, subprocess, datetime
from concurrent.futures import ThreadPoolExecutor
U = 'https://d8j0ntlcm91z4.cloudfront.net/user_3FpkgcX2ClS1uZpslnzuCqE4l4r/hf_'
tsv, W, day, t0 = sys.argv[1:5]; span = int(sys.argv[5]) if len(sys.argv) > 5 else 900
os.makedirs(f'{W}/raw', exist_ok=True); start = datetime.datetime.strptime(day + t0, '%Y%m%d%H%M%S')
def one(line):
    i, j = line.split()[:2]; out = f'{W}/raw/{i}.png'
    if os.path.exists(out) and os.path.getsize(out) > 0: return None
    for s in range(span):
        t = (start + datetime.timedelta(seconds=s)).strftime('%Y%m%d_%H%M%S')
        r = subprocess.run(['curl', '-sfI', '-m', '10', f'{U}{t}_{j}.png'], capture_output=True)
        if r.returncode == 0:
            subprocess.run(['curl', '-sf', '-m', '120', '-o', out, f'{U}{t}_{j}.png'], check=True); return None
    return i
lines = [l for l in open(tsv) if l.strip()]
with ThreadPoolExecutor(16) as ex: miss = [m for m in ex.map(one, lines) if m]
print('missing:', ' '.join(miss) if miss else 'none')
