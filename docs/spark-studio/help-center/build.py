"""Builds the Help Center videos: a phone screen recording (record.cjs) + Evie's narration + big captions.

  python3 build.py <work dir> [name ...]
The work dir holds lines.json (node record.cjs --lines), aud/<name>.wav (narration), vid/<name>.webm and vid/<name>.steps.json
(record.cjs). Order: narration -> `build.py <work> lens` -> record with LEN=<work>/len.json -> `build.py <work>`.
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


def step_spans(wav, steps):
    """Where each step's words are in the narration: [(start, end)] in seconds, from the narration's own word times."""
    ws = words(wav)
    counts = [len(t.split()) for t in steps]
    n, out, c = sum(counts), [], 0
    for k in counts:
        a = min(len(ws) - 1, round(c * len(ws) / n)); b = min(len(ws) - 1, max(a, round((c + k) * len(ws) / n) - 1))
        out.append((max(0.0, ws[a].start - 0.08), ws[b].end + 0.2)); c += k
    return out


def lens(work, names):
    """len.json for record.cjs: seconds of words in every step."""
    L = {x['name']: x['steps'] for x in json.load(open(f'{work}/lines.json'))}
    p = f'{work}/len.json'; out = json.load(open(p)) if os.path.exists(p) else {}
    for n in names:
        out[n] = [round(e - s, 2) for s, e in step_spans(f'{work}/aud/{n}.wav', L[n])]
        print(n, out[n])
    json.dump(out, open(p, 'w'))


def pcm(f, sr=44100):
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-f', 's16le', '-ac', '1', '-ar', str(sr), '-'],
                                        capture_output=True).stdout, np.int16).astype(np.float32)


def ass_time(s):
    return '%d:%02d:%05.2f' % (s // 3600, s % 3600 // 60, s % 60)


def build(work, name, steps):
    """Each step's words start just as that step starts on screen; the recording plays at normal speed (never sped up)."""
    wav, rec = f'{work}/aud/{name}.wav', f'{work}/vid/{name}.webm'
    marks = json.load(open(f'{work}/vid/{name}.steps.json'))
    os.makedirs(f'{work}/out', exist_ok=True)
    spans, sr = step_spans(wav, steps), 44100
    total = dur(rec)
    voice, track = pcm(wav), np.zeros(int(total * sr) + sr, np.float32)
    cue = []
    for k, ((s0, e0), at) in enumerate(zip(spans, marks)):
        at += 0.35
        seg = voice[int(s0 * sr):int(e0 * sr)]
        track[int(at * sr):int(at * sr) + len(seg)] += seg[:max(0, len(track) - int(at * sr))]
        end = marks[k + 1] if k + 1 < len(marks) else total
        parts = [p.strip() for p in re.split(r'(?<=[.?!])\s+', steps[k]) if p.strip()]   # one caption per sentence
        nw, c = sum(len(p.split()) for p in parts), 0
        for p in parts:
            t0 = at + (e0 - s0) * c / nw; c += len(p.split())
            cue.append([t0, at + (e0 - s0) * c / nw, p])
    for k in range(len(cue)):   # a caption stays up until the next one starts
        cue[k][1] = cue[k + 1][0] if k + 1 < len(cue) else total
    track = np.clip(track, -32768, 32767).astype(np.int16)
    tmp = f'{work}/out/{name}.voice.wav'
    import wave
    with wave.open(tmp, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(track.tobytes())
    sub = f'{work}/out/{name}.ass'
    with open(sub, 'w') as f:
        f.write(f"""[Script Info]
PlayResX: {W}
PlayResY: {H}
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, Alignment, MarginL, MarginR, MarginV, BorderStyle, Outline, Shadow
Style: C, Liberation Sans, 38, &H00FFFFFF, &H00000000, &H00000000, -1, 2, 36, 36, 34, 1, 0, 0

[Events]
Format: Layer, Start, End, Style, Text
""")
        for s0, e0, t in cue:
            f.write(f'Dialogue: 0,{ass_time(s0)},{ass_time(e0)},C,{t}\n')
    out = f'{work}/out/{name}.mp4'
    vf = f'[0:v]scale=-2:{PH},pad={W}:{H}:(ow-iw)/2:14:color={BG},fps=30,ass={sub}[v]'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', rec, '-i', tmp, '-filter_complex', vf + f';[1:a]atrim=0:{total:.2f}[a]',
                    '-map', '[v]', '-map', '[a]', '-t', f'{total:.2f}', '-c:v', 'libx264', '-preset', 'slow', '-crf', '28', '-pix_fmt', 'yuv420p',
                    '-c:a', 'aac', '-b:a', '96k', '-movflags', '+faststart', out], check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{min(total - 0.5, max(1.0, total * 0.55)):.2f}', '-i', out,
                    '-frames:v', '1', '-q:v', '4', f'{work}/out/{name}.jpg'], check=True)
    os.remove(sub); os.remove(tmp)
    print(name, f'{total:.1f}s', os.path.getsize(out) // 1024, 'KB')


if __name__ == '__main__':
    # python3 build.py <work> lens [name ...]   -> len.json (step lengths for record.cjs)
    # python3 build.py <work> [name ...]        -> out/<name>.mp4 + .jpg
    work, args = sys.argv[1], sys.argv[2:]
    lines = {x['name']: x['steps'] for x in json.load(open(f'{work}/lines.json'))}
    if args[:1] == ['lens']:
        lens(work, args[1:] or list(lines))
    else:
        for n in args or list(lines):
            build(work, n, lines[n])
