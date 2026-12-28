"""Lip-sync measure for one talking clip: does a visible mouth open and close with the voice?

Tracks every face's inner-lip gap with MediaPipe face landmarks, compares it with the voice level frame by frame, and picks the
face that follows the voice best (the speaker). Prints JSON.
"""
import json, os, subprocess, sys
FFMPEG = os.environ.get('FFMPEG', 'ffmpeg'); FFPROBE = os.environ.get('FFPROBE', 'ffprobe')
import numpy as np
import mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions

FPS = 25


def frames(path, w=540):
    p = subprocess.run([FFPROBE, '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', path],
                       capture_output=True, text=True).stdout.strip().split(',')
    W, H = int(p[0]), int(p[1]); h = int(round(H * w / W / 2) * 2)
    raw = subprocess.run([FFMPEG, '-v', 'error', '-i', path, '-vf', f'fps={FPS},scale={w}:{h}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                         capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)


def voice(path, n):
    raw = subprocess.run([FFMPEG, '-v', 'error', '-i', path, '-vn', '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True).stdout
    a = np.frombuffer(raw, np.int16).astype(float)
    step = 16000 // FPS
    seg = lambda i: a[i * step:(i + 1) * step]
    db = np.array([20 * np.log10(np.sqrt((seg(i) ** 2).mean() + 1) / 32768) if len(seg(i)) else -91.0 for i in range(n)])
    return db


def _detect(lm, img):
    return lm.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(img))).face_landmarks


def _resize(img, side):
    import cv2
    return cv2.resize(img, (side, side), interpolation=cv2.INTER_LINEAR)


def check(path, model):
    fr = frames(path, 720)
    n, H, W = fr.shape[0], fr.shape[1], fr.shape[2]
    lm = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(
        base_options=BaseOptions(model_asset_path=model), num_faces=2, running_mode=vision.RunningMode.IMAGE,
        min_face_detection_confidence=0.3, min_face_presence_confidence=0.3))
    # 1. Find faces: zoomed-in squares over the frame (the finder only sees close faces), every half second.
    found = []   # (cx, cy, size) in pixels
    for k in range(0, n, FPS // 2):
        for side in (W // 2, int(W * 0.75)):
            for y0 in range(0, H - side + 1, side // 2):
                for x0 in range(0, W - side + 1, max(1, (W - side) // 2) if W > side else 1):
                    crop = fr[k, y0:y0 + side, x0:x0 + side]
                    for face in _detect(lm, _resize(crop, 512)):
                        xs = [p.x for p in face]; ys = [p.y for p in face]
                        sz = (max(ys) - min(ys)) * side
                        found.append((x0 + np.mean(xs) * side, y0 + np.mean(ys) * side, sz))
    # cluster into people
    people = []
    for cx, cy, sz in found:
        p = next((p for p in people if np.hypot(p[0] - cx, p[1] - cy) < max(p[2], sz)), None)
        if p is None: people.append([cx, cy, sz, 1])
        else: p[0] = (p[0] * p[3] + cx) / (p[3] + 1); p[1] = (p[1] * p[3] + cy) / (p[3] + 1); p[2] = max(p[2], sz); p[3] += 1
    tracks = []
    # 2. Follow each person frame by frame in a square around their face, and read the lip gap.
    for cx, cy, sz, _ in people:
        side = int(min(W, H, max(sz * 3, 120)))
        gaps = [np.nan] * n
        for i in range(n):
            x0 = int(min(max(0, cx - side / 2), W - side)); y0 = int(min(max(0, cy - side / 2), H - side))
            faces = _detect(lm, _resize(fr[i, y0:y0 + side, x0:x0 + side], 384))
            if not faces: continue
            face = min(faces, key=lambda f: abs(f[1].x - 0.5) + abs(f[1].y - 0.5))
            pt = lambda k: np.array([face[k].x, face[k].y])
            size = np.linalg.norm(pt(10) - pt(152))
            if size < 0.05: continue
            gaps[i] = np.linalg.norm(pt(13) - pt(14)) / size
            cx, cy = x0 + face[1].x * side, y0 + face[1].y * side   # follow the nose
        tracks.append({'gap': gaps})
    lm.close()
    db = voice(path, len(fr))
    speech = db > max(db.max() - 18, -45)
    if speech.sum() < FPS * 0.5:
        return {'verdict': 'skip', 'why': 'no clear speech'}
    best = None
    for t in tracks:
        g = np.array(t['gap'])
        seen = ~np.isnan(g)
        if (seen & speech).sum() < speech.sum() * 0.5: continue      # mouth hidden for most of the speech
        gi = np.interp(np.arange(len(g)), np.where(seen)[0], g[seen])
        # best match within +-0.24 s (mouths often lead the sound slightly)
        cs = []
        for lag in range(-6, 7):
            a, b = (gi[lag:], db[:len(db) - lag]) if lag >= 0 else (gi[:lag], db[-lag:])
            cs.append((np.corrcoef(a, b)[0, 1] if a.std() > 0 and b.std() > 0 else 0, lag))
        corr, lag = max(cs)
        talk = gi[speech]; quiet = gi[~speech] if (~speech).any() else np.array([gi.min()])
        res = {'corr': round(float(corr), 2), 'lag_s': round(lag / FPS, 2), 'open_speech': round(float(np.percentile(talk, 90)), 3),
               'move_speech': round(float(talk.std()), 3), 'open_quiet': round(float(np.median(quiet)), 3), 'seen': round(float((seen & speech).sum() / speech.sum()), 2)}
        # the last words on their own: the final 1.2 s of speech (a good start must not hide a weak finish)
        # the final phrase: the last run of speech (gaps under 0.3 s joined), at least 0.4 s
        sp = np.where(speech)[0]; k = len(sp) - 1
        while k > 0 and sp[k] - sp[k - 1] <= int(FPS * 0.3): k -= 1
        last = np.arange(sp[k], sp[-1] + 1)
        if len(last) < FPS * 0.4: last = np.arange(max(0, sp[-1] - int(FPS * 0.4)), sp[-1] + 1)
        res['move_end'] = round(float(gi[last].std()), 3)
        res['open_end'] = round(float(np.percentile(gi[last], 90)), 3)
        res['end_from'] = round(float(last[0] / FPS), 2); res['end_to'] = round(float((last[-1] + 1) / FPS), 2)
        res['open_end_ratio'] = round(float(res['open_end'] / max(res['open_speech'], 1e-3)), 2)
        # quiet stretches where this face is seen with the mouth resting: usable as a silent reaction shot
        rest = (~speech) & seen & (np.nan_to_num(g, nan=1.0) < max(res['open_quiet'] * 2.5, 0.03))
        wins, st = [], None
        for i, r in enumerate(list(rest) + [False]):
            if r and st is None: st = i
            if not r and st is not None:
                if i - st >= FPS * 0.8: wins.append([round(st / FPS, 2), round(i / FPS, 2)])
                st = None
        res['quiet'] = wins
        if best is None or res['corr'] > best['corr']: best = res
    if best is None:
        return {'verdict': 'fail', 'why': "the speaker's mouth is not visible while they talk"}
    ok = best['corr'] >= 0.25 and best['move_speech'] >= 0.02
    best['verdict'] = 'pass' if ok else 'fail'
    if not ok:
        best['why'] = 'the mouth barely moves while the voice speaks' if best['move_speech'] < 0.02 else 'the mouth does not follow the voice'
    return best


if __name__ == '__main__':
    print(json.dumps(check(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else 'face_landmarker.task')))
