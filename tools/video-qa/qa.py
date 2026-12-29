#!/usr/bin/env python3
"""One check for every finished video before it goes to a customer or gets posted.
Joseph, 2026-12-24: "Make sure we are using every safeguard that we have to check each finished product for any errors like
movement and the big one lip sync."

  python3 -I tools/video-qa/qa.py VIDEO [--script "exact words"] [--talking] [--out DIR] [--expect-motion] [--expect "..."]
        [--look] [--ref "Name=picture.jpg" ...] [--shape tall|wide|square]

Checks (each prints PASS, WARN or FAIL; the last line is QA PASS / QA FAIL):
  1. Basics: it plays, has sound when it should, size, length, loudness, no clipping.
  2. Hidden labels: no AI tool or vendor names left in the file's metadata (tours.py and the help builder re-encode).
  3. Words (--script): the spoken words match the script. Lip-sync tools sometimes drop or repeat a phrase.
  4. Lip sync (--talking): finds the face in every frame, measures how much the mouth moves, and lines that up with the
     voice. FAIL if the voice comes more than 0.1 s before the mouth moves, or
     more than 0.2 s after it (a real mouth leads its sound slightly), or keeps moving through silences.
     Also writes lipsync.jpg: the mouth every 0.2 s with the voice level under it (open on tall bars, closed on empty ones).
  5. Movement: sudden jumps inside a shot (a morph or glitch), frozen stretches (with --expect-motion), the face suddenly
     changing size or vanishing (talking clips), black or white flashes, and pictures that stand still 2 s or more (look stopped). Writes stills.jpg: a frame every second,
     to look at for warped hands, faces, rooms or text.
  6. Right face (--talking): every face in the shot is tried (Emma, the dog, a snowman...) and the one whose mouth follows
     the voice is judged. No more cropping by hand.
  7. Story (--expect "what the shot must show"): 9 frames go to a vision model that checks them against the description:
     right characters, clothes and props (and missing ones, e.g. "the dog has NO scarf"), movement in one direction (no
     running toward the camera then backwards), same look in every frame, no warped hands or faces. Writes story.jpg.
     About a cent per clip on the OpenRouter key (network secret on openrouter.ai). Model: QA_VISION_MODEL env.
  8. Cut sound (finished videos with several shots): the sound level just before and just after every cut. A sudden
     jump (a noise, chime or loud room sound starting on the cut) is flagged.
  9. Known mistakes: every picture check also looks for each mistake we've run into, listed in known-mistakes.md next to this
     file (closed eyes, a stranger or look-alike, a character twice, garbled text, rooms that change...). --look runs the
     picture check even without --expect. --ref attaches the character or product pictures it must match. Add a line to
     known-mistakes.md whenever a new kind of mistake slips through.
 10. Shape (--shape): FAIL if a tall order came back wide or the other way round.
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
    if has_a:   # the picture stopping before the sound (a frozen last frame, a missing end card: Darius plugin ad, 2026-12-26)
        sd = [float(x.get('duration') or 0) for x in j.get('streams', []) if x['codec_type'] in ('video', 'audio')]
        vd = float(vs.get('duration') or 0)
        if vd and max(sd) - vd > 0.3: say('FAIL', 'basics', f'the picture stops at {vd:.1f} s but the sound runs to {max(sd):.1f} s (frozen ending or missing end card)')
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


_SPANS = {}
def word_spans(v):
    """(start, end) of every spoken word, from the transcript (cached per file)."""
    if v not in _SPANS:
        from faster_whisper import WhisperModel
        segs, _ = WhisperModel('small', compute_type='int8').transcribe(audio(v), language='en', word_timestamps=True)
        _SPANS[v] = [(float(w.start), float(w.end)) for s_ in segs for w in (s_.words or [])]
    return _SPANS[v]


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


def face_tracks(fr):
    """Every face in the shot, followed across frames: a list of tracks, each a per-frame list like face_track()."""
    import cv2
    h, w = fr.shape[1:3]
    det = cv2.FaceDetectorYN_create(MODEL, '', (w, h), 0.6)
    tracks = []   # each: {'boxes': [...], 'last': (cx, cy, fw)}
    for i, f in enumerate(fr):
        _, fs = det.detect(cv2.cvtColor(f, cv2.COLOR_RGB2BGR))
        used = set()
        for b in (fs if fs is not None else []):
            cx, cy, fw = b[0] + b[2] / 2, b[1] + b[3] / 2, b[2]
            mx, my = (b[10] + b[12]) / 2, (b[11] + b[13]) / 2
            box = (int(b[0]), int(b[1]), int(b[2]), int(b[3]), int(mx), int(my), int(max(8, abs(b[12] - b[10]))), float(b[14]))
            best = None
            for k, t in enumerate(tracks):
                if k in used or t['boxes'][i] is not None: continue
                dist = abs(cx - t['last'][0]) + abs(cy - t['last'][1])
                if dist < 0.8 * max(fw, t['last'][2]) and (best is None or dist < best[0]): best = (dist, k)
            if best is None:
                tracks.append({'boxes': [None] * len(fr), 'last': None}); best = (0, len(tracks) - 1)
            t = tracks[best[1]]; t['boxes'][i] = box; t['last'] = (cx, cy, fw); used.add(best[1])
    out = [t['boxes'] for t in tracks if sum(b is not None for b in t['boxes']) >= 0.3 * len(fr)]
    return sorted(out, key=lambda bx: -sum(b is not None for b in bx))


def mouth_motion(fr, boxes, sw, sh):
    mot = np.zeros(len(fr))
    for i in range(1, len(fr)):
        b = boxes[i] or boxes[i - 1]
        if not b: continue
        mx, my, mw = b[4], b[5], b[6]   # around the lips: wider than the corners, more room below (the jaw opens down)
        y0, y1, x0, x1 = max(0, my - int(mw * 0.35)), min(sh, my + int(mw * 0.6)), max(0, mx - int(mw * 0.75)), min(sw, mx + int(mw * 0.75))
        a, c = fr[i, y0:y1, x0:x1].astype(np.float32), fr[i - 1, y0:y1, x0:x1].astype(np.float32)
        if a.size and a.shape == c.shape: mot[i] = np.abs(a - c).mean()
    return mot


def mouth_open(fr, boxes, sw, sh):
    """How open the mouth is in each frame: the share of the lip area that is dark mouth inside or bright teeth. Head, hand and
    camera movement hardly change it, unlike the frame-to-frame change (mouth_motion). Joseph, 2026-12-26: "The checker didn't
    work on mayas video her lip sync is off" (the frame-change measure read a 0.36 s slip on a clip that was in sync; the
    "fix" then pushed the voice 0.3 s early and the same measure passed it). This is now the main lip sync measure."""
    o = np.full(len(fr), np.nan)
    for i, b in enumerate(boxes):
        if not b: continue
        mx, my, mw = b[4], b[5], b[6]
        y0, y1, x0, x1 = max(0, my - int(mw * 0.25)), min(sh, my + int(mw * 0.35)), max(0, mx - int(mw * 0.45)), min(sw, mx + int(mw * 0.45))
        g = fr[i, y0:y1, x0:x1].astype(np.float32).mean(2)
        if g.size < 20: continue
        med = np.median(g); o[i] = ((g < med * 0.55) | (g > med * 1.6)).mean()
    return np.where(np.isnan(o), np.nanmean(o) if np.isfinite(o).any() else 0, o)


def sync(mot, env):
    m2 = np.convolve(mot, np.ones(3) / 3, 'same'); e2 = np.convolve(env, np.ones(3) / 3, 'same')
    zm = (m2 - m2.mean()) / (m2.std() + 1e-9); ze = (e2 - e2.mean()) / (e2.std() + 1e-9)
    best, lag = -9, 0
    for L in range(-12, 13):   # +-0.48 s
        if L >= 0: c = np.mean(zm[L:] * ze[:len(ze) - L])
        else: c = np.mean(zm[:L] * ze[-L:])
        if c > best: best, lag = c, L
    return m2, e2, best, lag


def syncnet(v):
    """SyncNet's reading (trained lip sync model, the most accurate judge we have): offset in 25 fps frames, + = voice first.
    Needs syncnet/setup.sh run once; skipped with a note when it isn't installed."""
    here = os.path.dirname(os.path.abspath(__file__))
    if not os.path.isfile(os.path.join(here, 'syncnet', 'data', 'syncnet_v2.model')):
        print('      syncnet: not installed (run tools/video-qa/syncnet/setup.sh once): judge lip sync by eye'); return
    r = run([sys.executable, os.path.join(here, 'syncnet', 'run.py'), v])
    m = re.search(rb'offset (-?\d+) confidence ([\d.]+)', r.stdout or b'')
    if not m: say('WARN', 'syncnet', 'could not read the face: judge lip sync by eye'); return
    off, conf = int(m.group(1)), float(m.group(2)); sec = off * 0.04
    side = 'voice before the mouth' if off > 0 else 'mouth before the voice'
    lvl = 'PASS' if abs(off) <= 1 else 'WARN' if abs(off) == 2 else 'FAIL'
    if conf < 1.5 and lvl == 'FAIL': lvl = 'WARN'   # weak reading: the eyes decide
    say(lvl, 'syncnet', f'{side} by {abs(sec):.2f} s ({off:+d} frames), confidence {conf:.1f}' + (' (weak)' if conf < 1.5 else ''))


def lipsync(v, d, w, h, out):
    fps = 25
    sw = 480; sh = int(h * sw / w) // 2 * 2
    fr = frames(v, sw, sh, fps)
    sr = 16000; a = audio(v, sr); hop = sr // fps
    env = np.array([np.sqrt(np.mean(a[i * hop:(i + 1) * hop] ** 2)) if i * hop < len(a) else 0 for i in range(len(fr))])
    tracks = face_tracks(fr) or [face_track(fr)]
    if len(tracks) > 1:   # several faces (girl, dog, snowman...): judge the one whose mouth follows the voice
        # The face finder is surer of human faces (about 0.9) than of a cartoon dog or snowman (0.5-0.83): prefer those.
        conf = [np.mean([b[7] for b in t if b and len(b) > 7] or [0.9]) for t in tracks]
        cand = [k for k in range(len(tracks)) if conf[k] >= 0.86] or list(range(len(tracks)))
        scored = sorted(((sync(mouth_motion(fr, tracks[k], sw, sh), env)[2], k) for k in cand), reverse=True)
        if len(scored) == 1: scored.append((float('nan'), -1))
        k = scored[0][1]; b0 = next(b for b in tracks[k] if b)
        print(f'      {len(tracks)} faces in the shot; judging the speaking one (around {100 * b0[4] // sw}% across,'
              f' {100 * b0[5] // sh}% down)' + (f'; next best face {scored[1][0]:.2f}' if scored[1][1] >= 0 else '; the others look like animals or toys'))
        boxes = tracks[k]
    else:
        boxes = tracks[0]
    found = [b for b in boxes if b]
    if len(found) > 10:   # drop stray "faces" far from the speaker's size or place (an end card or logo read as a face: Darius plugin ad)
        mw_ = np.median([b[2] for b in found]); mx_ = np.median([b[4] for b in found]); my_ = np.median([b[5] for b in found])
        boxes = [b if b and 0.6 * mw_ < b[2] < 1.6 * mw_ and abs(b[4] - mx_) < mw_ and abs(b[5] - my_) < mw_ else None for b in boxes]
        found = [b for b in boxes if b]
    share = len(found) / max(1, len(boxes))
    if share < 0.6:
        say('FAIL' if share < 0.2 else 'WARN', 'lip sync', f'the face was found in only {share:.0%} of frames (turned away, covered, or not a face)')
        if share < 0.2: return
    # mouth = lower middle of the face box; motion = change between frames there
    mot = mouth_motion(fr, boxes, sw, sh)
    # face size jumps / disappearing (a morph or a cut inside a talking clip)
    sizes = np.array([b[2] if b else np.nan for b in boxes])
    jumps = [i / fps for i in range(1, len(sizes)) if not np.isnan(sizes[i]) and not np.isnan(sizes[i - 1]) and abs(sizes[i] - sizes[i - 1]) > 0.25 * sizes[i - 1]]
    say('WARN' if jumps else 'PASS', 'face steady', ('face changes size suddenly at ' + ', '.join(f'{t:.1f}s' for t in jumps[:6])) if jumps else 'no sudden face changes')
    # judge only the stretch where the speaker is on screen: an end card or title after the talking
    # waters the match down until the weaker frame-change reading takes over (Darius plugin ad, 2026-12-26)
    on = [i for i, b in enumerate(boxes) if b]; i0, i1 = on[0], on[-1] + 1
    op = np.asarray(mouth_open(fr, boxes, sw, sh), float)
    m2, e2, best, lag = sync(mot[i0:i1], env[i0:i1])
    _, _, best_o, lag_o = sync(op[i0:i1], env[i0:i1])
    # voice with a still mouth: the talking tool sometimes closes the mouth (a smile) while the words go on. Joseph, 2026-12-26:
    # "Darius's mouth didn't move for his last lines" ("Search Spark Studios for Claude" over a closed smile).
    win = int(0.8 * fps); talk = np.zeros(len(fr), bool)   # talking = inside a spoken word (loudness alone counts pauses)
    for ws, we in word_spans(v): talk[int(ws * fps):int(np.ceil(we * fps))] = True
    spread = np.nanstd(op[i0:i1][talk[i0:i1]]) if talk[i0:i1].any() else 0
    still = []
    for i in range(i0, i1 - win):
        seg = slice(i, i + win)
        if talk[seg].mean() >= 0.7 and all(boxes[k] for k in range(i, i + win)) and np.nanstd(op[seg]) < 0.06 * spread:
            if still and i <= still[-1][1] + 1: still[-1][1] = i + win
            else: still.append([i, i + win])
    if still:
        say('FAIL', 'mouth still', 'the voice talks but the mouth hardly moves at ' + ', '.join(f'{a_ / fps:.1f}-{b_ / fps:.1f}s' for a_, b_ in still[:5])
            + ' (look at the clip: remake it, or cut away from the face there)')
    print(f'      mouth opening: {"after" if lag_o > 0 else "before"} the voice by {abs(lag_o) / fps:.2f} s, match {best_o:.2f};'
          f' frame change: {"after" if lag > 0 else "before"} by {abs(lag) / fps:.2f} s, match {best:.2f}')
    if best_o < 0.15 and best_o >= 0.05 and abs(lag - lag_o) / fps > 0.15:
        # weak opening reading that disagrees with frame change: frame change has been wrong before, so neither may decide
        say('WARN', 'lip sync', f'the two readings disagree (opening {lag_o / fps:+.2f} s, frame change {lag / fps:+.2f} s):'
            ' judge it by eye at the words with p, b or m (lips must close ON the sound) in lipsync.jpg and the clip')
        return
    if best_o >= 0.15: best, lag = best_o, lag_o   # mouth opening is the judge; frame change only when the opening can't be read
    off = lag / fps
    # A real mouth moves ~0.05-0.1 s before its sound. Voice ahead of the mouth (off > 0) is noticed sooner than voice behind it.
    lvl = 'FAIL' if off > 0.1 or off < -0.2 or best < 0.15 else 'WARN' if off > 0.04 or off < -0.16 or best < 0.3 else 'PASS'
    partly = share < 0.6 and lvl == 'FAIL'   # face at the edge or turned away: the numbers can't be trusted, eyes decide
    say('WARN' if partly else lvl, 'lip sync', f'mouth {"after" if off > 0 else "before"} the voice by {abs(off):.2f} s, match {best:.2f}'
        + ('' if best >= 0.15 else ' (weak: mouth movement hardly follows the voice)')
        + (' (face only partly visible: judge it by eye in lipsync.jpg and the clip)' if partly else ''))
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
    if len(fr) < 3: return []
    diff = np.array([np.abs(fr[i] - fr[i - 1]).mean() for i in range(1, len(fr))])
    med = np.median(diff) + 0.5
    spikes = [(i + 1) / fps for i in range(len(diff)) if diff[i] > max(18, 6 * med)]
    say('WARN' if spikes else 'PASS', 'jumps', ('sudden jumps (a cut, morph or glitch) at ' + ', '.join(f'{t:.1f}s' for t in spikes[:8])
        + ' (fine if those are planned cuts between scenes)') if spikes else 'smooth inside every shot')
    lum = fr.mean(axis=(1, 2, 3))
    flash = [i / fps for i in range(1, len(lum) - 1) if (lum[i] < 12 or lum[i] > 245) and abs(lum[i] - lum[i - 1]) > 40]
    say('FAIL' if flash else 'PASS', 'flashes', ('black or white flash at ' + ', '.join(f'{t:.1f}s' for t in flash[:5])) if flash else 'none')
    # Joseph, 2026-12-29 ("2-3 stop in the middle"): a picture that sits completely still looks like the video stopped.
    # Any run of identical frames of 2 s or more before the last 5 s (where an end card may rest) fails.
    frozen, run0 = [], None
    for i, x in enumerate(list(diff) + [99]):
        if x < 0.15 and run0 is None: run0 = i
        elif x >= 0.15 and run0 is not None:
            if (i - run0) / fps >= 2.0 and run0 / fps < d - 5: frozen.append((run0 / fps, i / fps))
            run0 = None
    say('FAIL' if frozen else 'PASS', 'picture stops', ('the picture stands still (looks stopped) ' + ', '.join(f'{a:.1f}-{b:.1f}s' for a, b in frozen[:5])
        + ': give it movement or a shorter hold') if frozen else 'keeps moving until the end card')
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
    return spikes


def cut_sound(v, cuts):
    """A sudden rise in loudness right on a cut (stray noise or chime from a clip, music that snaps instead of easing)."""
    sr = 8000; a = audio(v, sr); st = sr // 10
    lv = np.array([20 * np.log10(np.sqrt(np.mean(a[i:i + st] ** 2)) + 1e-6) for i in range(0, len(a) - st, st)])
    bad = []
    for t in cuts:
        k = int(round(t * 10))
        if k < 6 or k + 3 > len(lv): continue
        before, after = np.median(lv[k - 6:k]), np.max(lv[k:k + 3])
        if after - before >= 10 and after > -30: bad.append((t, after - before))
    say('WARN' if bad else 'PASS', 'cut sound', ('the sound jumps up right on the cut at ' + ', '.join(f'{t:.1f}s (+{j:.0f} dB)' for t, j in bad[:6])
        + ' (listen there: a noise or chime from the clip, or music that snaps; ease it in)') if bad else
        (f'no sudden sound jumps at the {len(cuts)} cuts' if cuts else 'no cuts'))


def known_mistakes():
    """The picture-check lines of known-mistakes.md, without the bracketed notes on where we saw them."""
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'known-mistakes.md')
    try: txt = open(p).read()
    except OSError: return []
    sec = txt.split('## What the picture check looks for', 1)[-1].split('\n## ', 1)[0]
    return [re.sub(r'\s*\([^()]*\)\s*$', '', l[2:]).strip() for l in sec.splitlines() if l.startswith('- ')]


def story(v, d, w, h, expect, out, refs=()):
    """Frames + the shot description to a vision model: wrong props, reversed movement, changing looks, warped bodies."""
    import base64, urllib.request
    n = 9; tw = 300; th = int(h * tw / w) // 2 * 2
    fr = frames(v, tw, th, max(0.5, n / max(d, 0.5)))
    idx = np.linspace(0, len(fr) - 1, n).astype(int) if len(fr) else []
    cols = 3 if th <= tw else 9
    sheet = Image.new('RGB', (cols * (tw + 4), (n + cols - 1) // cols * (th + 20)), 'white')
    for j, i in enumerate(idx):
        x, y = j % cols * (tw + 4), j // cols * (th + 20); sheet.paste(Image.fromarray(fr[i]), (x, y))
        ImageDraw.Draw(sheet).text((x + 4, y + th + 4), f'#{j + 1}  {i / len(fr) * d:.1f}s', fill='black')
    sheet.save(f'{out}/story.jpg', quality=88)
    import io; buf = io.BytesIO(); sheet.save(buf, 'JPEG', quality=88)
    ref_parts = []
    for nm, pth in [(nm, pth) for nm, pth in refs if os.path.isfile(pth)][:4]:
        im = Image.open(pth).convert('RGB'); im.thumbnail((512, 512)); rb = io.BytesIO(); im.save(rb, 'JPEG', quality=85)
        ref_parts.append({'type': 'image_url', 'image_url': {'url': 'data:image/jpeg;base64,' + base64.b64encode(rb.getvalue()).decode()}})
    km = known_mistakes()
    refs = [(nm, pth) for nm, pth in refs if os.path.isfile(pth)]
    prompt = (f"The first image holds {n} frames from one AI-generated video shot, in time order (numbered, left to right, then down). "
              + (f"After it come reference pictures, in this order: {', '.join(nm for nm, _ in refs)}. Each character or product in the "
                 "video must clearly be the one in its reference picture (same face, skin tone, hair, age, build; same product shape, "
                 "color and label), never a stranger or a look-alike. " if refs else '')
              + f"The shot MUST show: {expect or 'nothing in particular was described; judge it against the known mistakes below'}\n\nCheck strictly, as a viewer would:\n"
              "1. Every frame matches the description: right characters, clothes, colors and props, and anything the "
              "description says is NOT there is really absent.\n"
              "2. Movement goes the way the description says and stays consistent: nobody reverses, walks or runs "
              "backwards, slides, or comes toward the camera when they should move away (compare positions frame to frame).\n"
              "3. Each character looks the same in every frame (face, hair, clothes, size).\n"
              "4. No warped or extra hands, fingers, limbs or faces, and no objects appearing or vanishing in the middle of the picture.\n"
              + ("5. None of these mistakes we have seen before (each one is a problem if it happens):\n" + "\n".join("   - " + m for m in km) + "\n" if km else "")
              +
              "Normal, NOT problems: someone walking or running into or out of the picture at its edge; turning the head or "
              "glancing back while still moving the right way; small natural steps once someone has arrived (stepping back to pull "
              "a door open, shifting weight); small camera moves; frame #1 still settling. Judge the overall direction "
              "of travel, not one step.\n"
              'Reply with JSON only: {"pass": true or false, "problems": ["frame #N: short plain description", ...]}. '
              "pass is false if any problem would be noticed by a viewer.")
    body = json.dumps({'model': os.environ.get('QA_VISION_MODEL', 'anthropic/claude-sonnet-5.6'), 'temperature': 0,
                       'messages': [{'role': 'user', 'content': [{'type': 'text', 'text': prompt}, {'type': 'image_url',
                       'image_url': {'url': 'data:image/jpeg;base64,' + base64.b64encode(buf.getvalue()).decode()}}] + ref_parts}]}).encode()
    try:
        req = urllib.request.Request('https://openrouter.ai/api/v1/chat/completions', body, {'Content-Type': 'application/json',
              'Authorization': 'Bearer ' + os.environ.get('OPENROUTER_API_KEY', 'proxy-injected')})   # the proxy injects the real key
        txt = json.loads(urllib.request.urlopen(req, timeout=120).read())['choices'][0]['message']['content']
        j = json.loads(re.search(r'\{.*\}', txt, re.S).group(0))
    except Exception as e:
        say('WARN', 'story', f'could not run the check ({str(e)[:80]}): look at {out}/story.jpg yourself'); return
    probs = [str(p) for p in j.get('problems', [])]
    say('PASS' if j.get('pass') and not probs else 'FAIL', 'story', '; '.join(probs[:5]) if probs else 'every frame matches the description')
    print(f'      frames sent: {out}/story.jpg')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('video'); ap.add_argument('--script', default=''); ap.add_argument('--talking', action='store_true')
    ap.add_argument('--expect-motion', action='store_true'); ap.add_argument('--out', default='')
    ap.add_argument('--expect', default='', help='what the shot must show (story check)')
    ap.add_argument('--look', action='store_true', help='run the picture check (known mistakes) even without --expect')
    ap.add_argument('--ref', action='append', default=[], help='"Name=picture" the video must match (repeatable)')
    ap.add_argument('--shape', default='', choices=['', 'tall', 'wide', 'square'])
    o = ap.parse_args()
    out = o.out or os.path.splitext(o.video)[0] + '-qa'; os.makedirs(out, exist_ok=True)
    print('QA', o.video)
    b = basics(o.video, o.talking)
    if not b: print('QA FAIL'); sys.exit(1)
    d, w, h, has_a = b
    labels(o.video)
    if o.script and has_a: words(o.video, o.script)
    if o.talking: lipsync(o.video, d, w, h, out); syncnet(o.video)
    cuts = movement(o.video, d, w, h, out, o.expect_motion) or []
    if has_a and cuts: cut_sound(o.video, cuts)
    if o.expect or o.look or o.ref:
        story(o.video, d, w, h, o.expect, out, [tuple(x.split('=', 1)) for x in o.ref if '=' in x])
    if o.shape:
        got = 'square' if abs(w - h) <= 0.08 * max(w, h) else ('tall' if h > w else 'wide')
        say('PASS' if got == o.shape else 'FAIL', 'shape', f'{o.shape} ordered, {w}x{h} is {got}')
    ok = 'FAIL' not in results
    print('QA PASS' + (' (with warnings: look at them)' if 'WARN' in results else '') if ok else 'QA FAIL')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
