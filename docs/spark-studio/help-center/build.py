"""Builds the Help Center videos: a phone screen recording (record.cjs) + Evie's narration + big captions.

  python3 build.py <work dir> [name ...]
The work dir holds lines.json ([{name, text}]), aud/<name>.wav (narration) and vid/<name>.webm (recording).
Writes out/<name>.mp4 (720x1280) and out/<name>.jpg (poster). Upload both to the studio's img/help/ folder.
"""
import json, os, re, subprocess, sys
import numpy as np

W, H, PH = 720, 1280, 1060          # frame size; the phone screen is shown 1060 px tall, captions go below it
BG = '0x0F172A'


def dur(f):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f],
                                capture_output=True, text=True).stdout)


def words(wav):
    from faster_whisper import WhisperModel
    global _m
    if '_m' not in globals():
        _m = WhisperModel('small', compute_type='int8')
    a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', wav, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'],
                                     capture_output=True).stdout, np.float32)
    segs, _ = _m.transcribe(a, language='en', word_timestamps=True)
    return [w for s in segs for w in s.words]


def cues(text, wav, total):
    """Caption lines (short sentences) timed from the narration's own words."""
    parts = [p.strip() for p in re.split(r'(?<=[.?!:])\s+', text) if p.strip()]
    out = []
    for p in parts:   # long sentences become two captions, split at a comma
        if len(p) > 70 and ', ' in p:
            k = p.index(', ', len(p) // 3) if ', ' in p[len(p) // 3:] else p.index(', ')
            out += [p[:k + 1], p[k + 2:]]
        else:
            out.append(p)
    ws = words(wav)
    n = sum(len(p.split()) for p in out)
    t, c = [], 0
    for p in out:
        i = min(len(ws) - 1, round(c * len(ws) / n))
        t.append(ws[i].start if ws else total * c / n)
        c += len(p.split())
    t[0] = 0
    return [(t[i], t[i + 1] if i + 1 < len(t) else total, out[i]) for i in range(len(out))]


def ass_time(s):
    return '%d:%02d:%05.2f' % (s // 3600, s % 3600 // 60, s % 60)


def build(work, name, text):
    wav, rec = f'{work}/aud/{name}.wav', f'{work}/vid/{name}.webm'
    os.makedirs(f'{work}/out', exist_ok=True)
    a, v = dur(wav), dur(rec)
    total = a + 0.8
    speed = max(1.0, (v - 0.6) / total)          # a longer recording plays a little faster so it ends with the words
    sub = f'{work}/out/{name}.ass'
    with open(sub, 'w') as f:
        f.write(f"""[Script Info]
PlayResX: {W}
PlayResY: {H}
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, Alignment, MarginL, MarginR, MarginV, BorderStyle, Outline, Shadow
Style: C, Liberation Sans, 40, &H00FFFFFF, &H00000000, &H00000000, -1, 2, 40, 40, 40, 1, 0, 0

[Events]
Format: Layer, Start, End, Style, Text
""")
        for s, e, t in cues(text, wav, a):
            f.write(f'Dialogue: 0,{ass_time(s)},{ass_time(e)},C,{t}\n')
    out = f'{work}/out/{name}.mp4'
    vf = (f'[0:v]setpts=PTS/{speed:.4f},scale=-2:{PH},pad={W}:{H}:(ow-iw)/2:14:color={BG},'
          f'tpad=stop_mode=clone:stop_duration=3,trim=0:{total:.2f},fps=30,ass={sub}[v]')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', rec, '-i', wav, '-filter_complex', vf + f';[1:a]apad,atrim=0:{total:.2f}[a]',
                    '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-preset', 'slow', '-crf', '27', '-pix_fmt', 'yuv420p',
                    '-c:a', 'aac', '-b:a', '96k', '-movflags', '+faststart', out], check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{min(total - 0.5, max(1.0, total * 0.55)):.2f}', '-i', out,
                    '-frames:v', '1', '-q:v', '4', f'{work}/out/{name}.jpg'], check=True)
    os.remove(sub)
    print(name, f'{total:.1f}s', f'x{speed:.2f}', os.path.getsize(out) // 1024, 'KB')


if __name__ == '__main__':
    work = sys.argv[1]
    lines = {x['name']: x['text'] for x in json.load(open(f'{work}/lines.json'))}
    for n in sys.argv[2:] or list(lines):
        build(work, n, lines[n])
