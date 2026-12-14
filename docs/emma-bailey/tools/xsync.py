# Exact lip-sync check (preferred over synccheck.py when music plays under the voices).
# Cross-correlates each talking clip's own sound with the finished video at that clip's place in the edit.
# Usage (in a folder with k.mp4 originals and s_k.mp4 edit segments):
#   python3 xsync.py FINAL.mp4 all_segments_in_order_csv talking_csv
# Each talking clip must be within 0.04 s (one frame). Last line: SYNC PASS / SYNC FAIL.
import subprocess, sys
import numpy as np


def dur(f):
    return float(subprocess.run(f"ffprobe -v error -show_entries format=duration -of csv=p=0 {f}",
                                shell=True, capture_output=True, text=True).stdout)


def pcm(f, ss, t):
    b = subprocess.run(f"ffmpeg -v error -ss {ss} -t {t} -i {f} -vn -ac 1 -ar 8000 -f s16le -",
                       shell=True, capture_output=True).stdout
    return np.frombuffer(b, np.int16).astype(float)


def env(x, hop=40):  # 5 ms loudness envelope
    n = len(x) // hop
    e = np.abs(x[:n * hop]).reshape(n, hop).mean(1)
    e = e - e.mean()
    return e / (e.std() + 1e-9)


final = sys.argv[1]
order = sys.argv[2].split(',')
talk = sys.argv[3].split(',')
off = 0.0
bad = 0
for k in order:
    d = dur(f's_{k}.mp4')
    if k in talk:
        t = min(d, 12)
        pre = min(off, 1.0)
        a = env(pcm(f'{k}.mp4', 0, t))
        b = env(pcm(final, off - pre, t + 2))
        c = np.correlate(b, a, 'valid')
        lag = np.argmax(c) * 0.005 - pre
        ok = abs(lag) <= 0.04
        bad += not ok
        print(k, 'start', round(off, 2), 'lag', round(lag, 3), 's', 'OK' if ok else 'OUT OF SYNC')
    off += d
print('SYNC', 'PASS' if not bad else f'FAIL ({bad})')
