"""Shortens long pauses in a narration wav (studio voices leave 2-5 s gaps between sentences).
  python3 tighten.py in.wav out.wav [max_pause_seconds=0.45]
Every quiet stretch (under -40 dB) longer than the limit is cut down to it; leading and trailing silence is removed."""
import subprocess, sys, wave
import numpy as np

src, dst = sys.argv[1], sys.argv[2]
K_S = float(sys.argv[3]) if len(sys.argv) > 3 else 0.45
sr, step = 44100, 0.02
a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-f', 's16le', '-ac', '1', '-ar', str(sr), '-'],
                                 capture_output=True).stdout, np.int16)
win = int(sr * step)
e = np.array([np.abs(a[i:i + win].astype(np.int32)).max() for i in range(0, len(a), win)])
quiet, keep, i, K = e < 32768 * 10 ** (-40 / 20), [], 0, int(K_S / step)
while i < len(e):
    j = i
    while j < len(e) and quiet[j] == quiet[i]:
        j += 1
    if quiet[i] and j - i > K:
        lead = 0 if i == 0 else K // 2
        tail = 0 if j == len(e) else K - K // 2
        keep += list(range(i, i + lead)) + list(range(j - tail, j))
    else:
        keep += list(range(i, j))
    i = j
out = np.concatenate([a[k * win:(k + 1) * win] for k in keep])
with wave.open(dst, 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(out.tobytes())
print(f'{len(a) / sr:.1f}s -> {len(out) / sr:.1f}s')
