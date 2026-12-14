# Lip-sync check for assembled videos (Joseph 2026-12-14: "make this a thing to check always").
# Compares the first spoken words of each original clip with the same moment in the finished video.
# Usage (in the folder with the clips k.mp4 and the edit segments s_k.mp4):
#   python3 synccheck.py FINAL.mp4 clip1,clip2,... talkingclip1,talkingclip2,...
# Prints offsets per talking clip; FAIL if any is off by more than 0.1 s.
import subprocess, sys
from faster_whisper import WhisperModel
m = WhisperModel('small', compute_type='int8')
def dur(f): return float(subprocess.run(f"ffprobe -v error -show_entries format=duration -of csv=p=0 {f}", shell=True, capture_output=True, text=True).stdout)
def words(f, ss=0, t=None):
    cmd = f"ffmpeg -v error -y -ss {ss} " + (f"-t {t} " if t else "") + f"-i {f} -vn -ac 1 -ar 16000 sc.wav"
    subprocess.run(cmd, shell=True)
    s, _ = m.transcribe('sc.wav', language='en', word_timestamps=True)
    return [w.start for seg in s for w in seg.words]
final = sys.argv[1]; order = sys.argv[2].split(','); talk = sys.argv[3].split(',')
off = 0; bad = 0
for k in order:
    d = dur(f's_{k}.mp4')
    if k in talk:
        a = words(f'{k}.mp4'); b = words(final, off, d)
        diffs = [round(y - x, 3) for x, y in zip(a[:6], b[:6])]
        mx = max(abs(x) for x in diffs) if diffs else 9
        print(k, 'start', round(off, 2), 'offsets', diffs, 'OK' if mx <= 0.1 else 'OUT OF SYNC'); bad += mx > 0.1
    off += d
print('SYNC', 'PASS' if not bad else f'FAIL ({bad})')
