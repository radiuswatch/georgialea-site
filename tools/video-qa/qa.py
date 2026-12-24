#!/usr/bin/env python3
"""One check for every finished video before it goes to a customer or gets posted.
Joseph, 2026-12-24: "Make sure we are using every safeguard that we have to check each finished product for any errors like
movement and the big one lip sync."

  python3 -I tools/video-qa/qa.py VIDEO [--script "exact words"] [--talking] [--out DIR] [--expect-motion]

Checks (each prints PASS, WARN or FAIL; the last line is QA PASS / QA FAIL):
  1. Basics: it plays, has sound when it should, size, length, loudness, no clipping.
  2. Hidden labels: no AI tool or vendor names left in the file's metadata (tours.py and the help builder re-encode).
  3. Words (--script): the spoken words match the script. Lip-sync tools sometimes drop or repeat a phrase.
  4. Lip sync (--talking): finds the face in every frame, measures how much the mouth moves, and lines that up with the
     voice. FAIL if the voice comes more than 0.1 s before the mouth moves, or
     more than 0.2 s after it (a real mouth leads its sound slightly), or keeps moving through silences.
     Also writes lipsync.jpg: the mouth every 0.2 s with the voice level under it (open on tall bars, closed on empty ones).
  5. Movement: sudden jumps inside a shot (a morph or glitch), frozen stretches (with --expect-motion), the face suddenly
     changing size or vanishing (talking clips), and black or white flashes. Writes stills.jpg: a frame every second,
     to look at for warped hands, faces, rooms or text.
Automatic checks catch most problems, not all: ALWAYS also look at stills.jpg (and lipsync.jpg for talking clips).
Needs ffmpeg, numpy, Pillow, OpenCV; faster-whisper for --script.
"""
import argparse, json, os, re, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw

VENDORS = [b'higgsfield', b'kling', b'seedance', b'bytedance', b'minimax', b'hailuo', b'runway', b'pika', b'luma', b'veo',
           b'sora', b'grok', b'xai', b'fal.ai', b'replicate', b'heygen', b'hedra', b'elevenlabs', b'openai', b'google']
results = []


def say(level, name, msg):
    results.append(level); print(f'{level:4} {name}: {msg}')


def run(cmd):
    return subprocess.run(cmd, capture_output=True)


def probe(v):
    j = json.loads(run(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', v]).stdout or b'{}')
    vs = [s for s in j.get('streams', []) if s['codec_type'] == 'video']
    a = [s for s in j.get('streams', []) if s['codec_type'] == 'audio']
    return j, (vs[0] if vs else None), bool(a)


def audio(v, sr=16000):
    # aresample first_pts=0 keeps the file's own timing: a voice that starts late gets silence in front (else raw output drops it)
    return np.frombuffer(run(['ffmpeg', '-v', 'error', '-i', v, '-vn', '-af', 'aresample=async=1:first_pts=0', '-ac', '1', '-ar', str(sr), '-f', 's16le', '-']).stdout,
                         np.int16).astype(np.float32) / 32768


def frames(v, w, h, fps):
    raw = run(['ffmpeg', '-v', 'error', '-i', v, '-vf', f'fps={fps}:start_time=0,scale={w}:{h}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']).stdout
    n = len(raw) // (w * h * 3)
    return np.frombuffer(raw[:n * w * h * 3], np.uint8).reshape(n, h, w, 3)


def basics(v, talking):
    j, vs, has_a = probe(v)
    if not vs: say('FAIL', 'basics', 'no picture in the file'); return None
    d = float(j['format'].get('duration', 0))
    w, h = int(vs['width']), int(vs['height'])
    say('PASS' if d > 0.5 else 'FAIL', 'basics', f'{w}x{h}, {d:.1f} s, {"with" if has_a else "NO"} sound')
    if talking and not has_a: say('FAIL', 'basics', 'a talking clip with no sound')
    if has_a:
        e = run(['ffmpeg', '-v', 'info', '-i', v, '-af', 'ebur128', '-f', 'null', '-']).stderr.decode(errors='ignore')
        m = re.findall(r'I:\s+(-?[\d.]+) LUFS', e)
        if m:
            lu = float(m[-1])
            say('PASS' if -22 <= lu <= -9 else 'WARN', 'loudness', f'{lu:.1f} LUFS (aim about -16 for social, -14 to -18 is fine)')
        pk = np.abs(audio(v)).max() if has_a else 0
        say('WARN' if pk >= 0.999 else 'PASS', 'clipping', 'the sound hits the ceiling (may crackle)' if pk >= 0.999 else 'none')
    return d, w, h, has_a


def labels(v):
    """Vendor names in the metadata tags, or in readable text runs (6+ letters) anywhere in the first/last few MB of the file.
    Raw compressed video contains short names like "veo" by chance, so only readable text is searched."""
    with open(v, 'rb') as f:
        data = f.read(4 << 20); f.seek(max(0, os.path.getsize(v) - (2 << 20))); data += b'\n' + f.read()
    text = b' '.join(re.findall(rb'[A-Za-z0-9 ._:/-]{8,}', data)).lower()   # text-like runs only
    meta = run(['ffprobe', '-v', 'error', '-show_entries', 'format_tags:stream_tags', '-of', 'json', v]).stdout.lower()
    hits = sorted({n.decode() for n in VENDORS if re.search(rb'(?<![a-z])' + re.escape(n) + rb'(?![a-z])', meta + b' ' + text)})
    say('FAIL' if hits else 'PASS', 'hidden labels', ('vendor names inside the file: ' + ', '.join(hits) +
        ' (re-encode with: ffmpeg -i in.mp4 -map_metadata -1 -c:v libx264 -c:a aac out.mp4)') if hits else 'none')


def words(v, script):
    from faster_whisper import WhisperModel
    m = WhisperModel('small', compute_type='int8')
    segs, _ = m.transcribe(audio(v), language='en')
    heard = ' '.join(s.text for s in segs)
    nums = 'zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty'.split()
    norm = lambda t: [nums[int(x)] if x.isdigit() and int(x) <= 20 else x
                      for x in re.sub(r'[^a-z0-9 ]', '', re.sub(r'[-–—]', ' ', t.lower())).split()]
    a, b = norm(script), norm(heard)
    import difflib
    sm = difflib.SequenceMatcher(None, a, b)
    ratio = sm.ratio()
    bad = [f'{tag}: "{" ".join(a[i1:i2])}" -> "{" ".join(b[j1:j2])}"' for tag, i1, i2, j1, j2 in sm.get_opcodes() if tag != 'equal']
    say('PASS' if ratio >= 0.93 else 'FAIL', 'words', f'{ratio:.0%} match' + ('' if ratio >= 0.93 else '; ' + '; '.join(bad[:4])))
    print('      heard:', heard.strip()[:300])


MODEL = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'models', 'yunet.onnx')   # OpenCV Zoo YuNet face finder (MIT)


def face_track(fr):
    """Per frame: (x, y, w, h, mouth_x, mouth_y, mouth_w) of the main face, or None. Uses the mouth-corner points."""
    import cv2
    h, w = fr.shape[1:3]
    det = cv2.FaceDetectorYN_create(MODEL, '', (w, h), 0.6)
    boxes, last = [], None
    for f in fr:
        _, fs = det.detect(cv2.cvtColor(f, cv2.COLOR_RGB2BGR))
        if fs is not None and len(fs):
            fs = sorted(fs, key=lambda b: -b[2] * b[3])
            if last is not None:   # keep following the same face when there are several
                fs = sorted(fs, key=lambda b: abs(b[0] - last[0]) + abs(b[1] - last[1]))
            b = fs[0]
            mx, my = (b[10] + b[12]) / 2, (b[11] + b[13]) / 2
            last = (int(b[0]), int(b[1]), int(b[2]), int(b[3]), int(mx), int(my), int(max(8, abs(b[12] - b[10]))))
            boxes.append(last)
        else:
            boxes.append(None)
    return boxes


def lipsync(v, d, w, h, out):
    fps = 25
    sw = 480; sh = int(h * sw / w) // 2 * 2
    fr = frames(v, sw, sh, fps)
    boxes = face_track(fr)
    found = [b for b in boxes if b]
    share = len(found) / max(1, len(boxes))
    if share < 0.6:
        say('FAIL' if share < 0.2 else 'WARN', 'lip sync', f'the face was found in only {share:.0%} of frames (turned away, covered, or not a face)')
        if share < 0.2: return
    # mouth = lower middle of the face box; motion = change between frames there
    mot = np.zeros(len(fr)); gap = 0
    for i in range(1, len(fr)):
        b = boxes[i] or boxes[i - 1]
        if not b: continue
        mx, my, mw = b[4], b[5], b[6]   # around the lips: wider than the corners, more room below (the jaw opens down)
        y0, y1, x0, x1 = max(0, my - int(mw * 0.35)), min(sh, my + int(mw * 0.6)), max(0, mx - int(mw * 0.75)), min(sw, mx + int(mw * 0.75))
        a, c = fr[i, y0:y1, x0:x1].astype(np.float32), fr[i - 1, y0:y1, x0:x1].astype(np.float32)
        if a.size and a.shape == c.shape: mot[i] = np.abs(a - c).mean()
    # face size jumps / disappearing (a morph or a cut inside a talking clip)
    sizes = np.array([b[2] if b else np.nan for b in boxes])
    jumps = [i / fps for i in range(1, len(sizes)) if not np.isnan(sizes[i]) and not np.isnan(sizes[i - 1]) and abs(sizes[i] - sizes[i - 1]) > 0.25 * sizes[i - 1]]
    say('WARN' if jumps else 'PASS', 'face steady', ('face changes size suddenly at ' + ', '.join(f'{t:.1f}s' for t in jumps[:6])) if jumps else 'no sudden face changes')
    # voice level at the same 25 fps
    sr = 16000; a = audio(v, sr); hop = sr // fps
    env = np.array([np.sqrt(np.mean(a[i * hop:(i + 1) * hop] ** 2)) if i * hop < len(a) else 0 for i in range(len(fr))])
    m2 = np.convolve(mot, np.ones(3) / 3, 'same'); e2 = np.convolve(env, np.ones(3) / 3, 'same')
    zm = (m2 - m2.mean()) / (m2.std() + 1e-9); ze = (e2 - e2.mean()) / (e2.std() + 1e-9)
    best, lag = -9, 0
    for L in range(-12, 13):   # +-0.48 s
        if L >= 0: c = np.mean(zm[L:] * ze[:len(ze) - L])
        else: c = np.mean(zm[:L] * ze[-L:])
        if c > best: best, lag = c, L
    off = lag / fps
    # A real mouth moves ~0.05-0.1 s before its sound. Voice ahead of the mouth (off > 0) is noticed sooner than voice behind it.
    lvl = 'FAIL' if off > 0.1 or off < -0.2 or best < 0.15 else 'WARN' if off > 0.04 or off < -0.16 or best < 0.3 else 'PASS'
    say(lvl, 'lip sync', f'mouth {"after" if off > 0 else "before"} the voice by {abs(off):.2f} s, match {best:.2f}'
        + ('' if best >= 0.15 else ' (weak: mouth movement hardly follows the voice)'))
    # mouth moving through silences (talking without sound, or the words changed)
    quiet = e2 < max(0.008, 0.12 * np.percentile(e2, 95))
    loud_mot = np.percentile(m2[~quiet], 60) if (~quiet).sum() > 5 else 0
    runs, i = [], 0
    while i < len(quiet):
        j = i
        while j < len(quiet) and quiet[j]: j += 1
        if j - i >= fps * 0.5 and loud_mot and np.mean(m2[i:j]) > 0.8 * loud_mot: runs.append((i / fps, j / fps))
        i = max(j, i + 1)
    # One short stretch is often just the mouth getting ready for the next word: flag it for eyes. Longer or repeated = FAIL.
    long_ = [x for x in runs if x[1] - x[0] >= 0.7]
    lvl = 'FAIL' if long_ or len(runs) > 1 else 'WARN' if runs else 'PASS'
    say(lvl, 'silent mouth', ('mouth keeps moving with no voice at ' + ', '.join(f'{s:.1f}-{e:.1f}s' for s, e in runs[:5])
        + ('' if lvl == 'FAIL' else ' (short: look at lipsync.jpg; fine if the mouth is just getting ready for the next word)'))
        if runs else 'mouth rests in the pauses')
    # the check sheet for eyes
    if found:
        cx = int(np.median([b[4] for b in found])); cy = int(np.median([b[5] for b in found]))
        mw = int(np.median([b[6] for b in found]) * 2.2)
        tiles = []
        for t in np.arange(0, min(d, 30), 0.2):
            k = min(len(fr) - 1, int(t * fps)); b = boxes[k]
            if b: cx, cy = b[4], b[5]
            crop = Image.fromarray(fr[k]).crop((cx - mw // 2, cy - mw // 3, cx + mw // 2, cy + mw // 3)).resize((120, 80))
            tile = Image.new('RGB', (120, 100), 'white'); tile.paste(crop, (0, 0))
            bar = int(min(1, env[k] / (np.percentile(env, 95) + 1e-9)) * 116)
            ImageDraw.Draw(tile).rectangle((2, 84, 2 + bar, 96), fill=(37, 99, 235)); ImageDraw.Draw(tile).text((88, 84), f'{t:.1f}', fill='black')
            tiles.append(tile)
        cols = 10; sheet = Image.new('RGB', (cols * 122, (len(tiles) + cols - 1) // cols * 102), 'white')
        for i, t in enumerate(tiles): sheet.paste(t, (i % cols * 122, i // cols * 102))
        sheet.save(f'{out}/lipsync.jpg', quality=85); print(f'      look at {out}/lipsync.jpg')


def movement(v, d, w, h, out, expect):
    fps = 10; sw = 320; sh = int(h * sw / w) // 2 * 2
    fr = frames(v, sw, sh, fps).astype(np.float32)
    if len(fr) < 3: return
    diff = np.array([np.abs(fr[i] - fr[i - 1]).mean() for i in range(1, len(fr))])
    med = np.median(diff) + 0.5
    spikes = [(i + 1) / fps for i in range(len(diff)) if diff[i] > max(18, 6 * med)]
    say('WARN' if spikes else 'PASS', 'jumps', ('sudden jumps (a cut, morph or glitch) at ' + ', '.join(f'{t:.1f}s' for t in spikes[:8])
        + ' (fine if those are planned cuts between scenes)') if spikes else 'smooth inside every shot')
    lum = fr.mean(axis=(1, 2, 3))
    flash = [i / fps for i in range(1, len(lum) - 1) if (lum[i] < 12 or lum[i] > 245) and abs(lum[i] - lum[i - 1]) > 40]
    say('FAIL' if flash else 'PASS', 'flashes', ('black or white flash at ' + ', '.join(f'{t:.1f}s' for t in flash[:5])) if flash else 'none')
    if expect:
        still, i, runs = diff < 0.6, 0, []
        while i < len(still):
            j = i
            while j < len(still) and still[j]: j += 1
            if j - i >= fps * 1.5: runs.append((i / fps, j / fps))
            i = max(j, i + 1)
        say('WARN' if runs else 'PASS', 'frozen', ('the picture stops moving at ' + ', '.join(f'{s:.1f}-{e:.1f}s' for s, e in runs[:5])) if runs else 'keeps moving')
    tiles = [Image.fromarray(fr[min(len(fr) - 1, int(t * fps))].astype(np.uint8)) for t in np.arange(0.5, d, 1.0)][:40]
    if tiles:
        tw, th = tiles[0].size; cols = 5 if th > tw else 4
        sheet = Image.new('RGB', (cols * (tw + 4), (len(tiles) + cols - 1) // cols * (th + 18)), 'white')
        for i, t in enumerate(tiles):
            x, y = i % cols * (tw + 4), i // cols * (th + 18); sheet.paste(t, (x, y)); ImageDraw.Draw(sheet).text((x + 4, y + th + 3), f'{i + 0.5:.1f}s', fill='black')
        sheet.save(f'{out}/stills.jpg', quality=85); print(f'      look at {out}/stills.jpg (warped hands, faces, rooms, misspelled text)')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('video'); ap.add_argument('--script', default=''); ap.add_argument('--talking', action='store_true')
    ap.add_argument('--expect-motion', action='store_true'); ap.add_argument('--out', default='')
    o = ap.parse_args()
    out = o.out or os.path.splitext(o.video)[0] + '-qa'; os.makedirs(out, exist_ok=True)
    print('QA', o.video)
    b = basics(o.video, o.talking)
    if not b: print('QA FAIL'); sys.exit(1)
    d, w, h, has_a = b
    labels(o.video)
    if o.script and has_a: words(o.video, o.script)
    if o.talking: lipsync(o.video, d, w, h, out)
    movement(o.video, d, w, h, out, o.expect_motion)
    ok = 'FAIL' not in results
    print('QA PASS' + (' (with warnings: look at them)' if 'WARN' in results else '') if ok else 'QA FAIL')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
