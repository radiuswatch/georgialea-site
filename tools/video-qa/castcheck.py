"""Cast check: is every person in a drama shot the right cast member? (Joseph, 2026-12-25: "Build the cast check into
Mini Dramas"; people swapped out of scenes is one of the main problems with AI videos.)

Usage:
  python3 castcheck.py SHOT.mp4|PICTURE.jpg [more ...] --cast cast.json --plan plan.json [--out DIR] [--json report.json]
cast.json: {"Eli": {"look": "young Black man, short locs, gray hoodie, tan apron", "ref": "portrait url or path"}, ...}
plan.json: {"c20": ["Marcus", "Eli"], "c21": {"cast": ["Marcus", "Eli"], "faces": ["Eli"], "extras": true}, ...}
           (key = file name without .mp4; "faces" = cast whose face is visible in the shot: each must match their saved
           portrait in 2+ frames. Fill it from the approved start picture, or from a good take: the JSON report's "seen")

Two checks per shot:
 1. Faces: every clearly visible face (taller than 7% of the picture) is matched against the saved cast portraits
    (OpenCV face detector + recognizer). Tested on The Shoeshine Boy: the right person scores 0.39-0.85, false detections
    (back of a head, a face bent down) 0.0-0.15, and look-alike cast members (Marcus/Walter) up to 0.55. So only one
    face result FAILS a shot: a face that clearly matches a cast member who is NOT in the shot (0.5+ and 0.15 above
    everyone in the shot) in 3+ frames. Unmatched faces are a WARN for the look check to settle.
 2. Look (decides identity): 12 frames plus the cast portraits and descriptions go to a vision model, which checks
    everyone, including people seen from behind or from the side: skin tone, hair, age, build. A different person =
    FAIL. Each cast member can list SIGNATURE features in cast.json ("must": hairstyle, a signature outfit piece); one that
    is clearly different or missing while in view = FAIL (this caught the look-alike young man with a short haircut and no
    apron in old shot 21). Other clothing differences = WARN (note) only.
Exit code 1 if any shot fails. --json writes a machine-readable report (the studio uses it to redo a failed shot once,
free, before the customer sees anything).
Costs about 1 to 2 cents per shot on the OpenRouter key (network secret on openrouter.ai). Model: QA_VISION_MODEL env.
"""
import argparse, base64, io, json, os, re, subprocess, sys, urllib.request
os.environ.setdefault('OPENCV_LOG_LEVEL', 'ERROR')
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
DET = os.path.join(HERE, 'models', 'yunet.onnx')
REC = os.path.join(HERE, 'models', 'sface.onnx')
REC_URL = 'https://media.githubusercontent.com/media/opencv/opencv_zoo/main/models/face_recognition_sface/face_recognition_sface_2021dec.onnx'
MATCH = 0.363   # OpenCV's recommended cosine threshold for this recognizer
N = 12


PICS = ('.jpg', '.jpeg', '.png', '.webp')


def frames(v, n=N, w=540):
    if v.lower().endswith(PICS):   # a start picture: one frame (check it before animating it)
        im = Image.open(v).convert('RGB'); im = im.resize((w, int(im.height * w / im.width)))
        return [(0.0, np.array(im))]
    d = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', v],
                             capture_output=True, text=True).stdout or 0)
    out = []
    for i in range(n):
        t = d * (i + 0.5) / n
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.2f}', '-i', v, '-frames:v', '1', '-vf', f'scale={w}:-2',
                              '-f', 'image2pipe', '-vcodec', 'png', '-'], capture_output=True).stdout
        if raw: out.append((t, np.array(Image.open(io.BytesIO(raw)).convert('RGB'))))
    return out


def load_img(src):
    if re.match(r'https?://', src):
        req = urllib.request.Request(src, headers={'User-Agent': 'Mozilla/5.0'})
        return np.array(Image.open(io.BytesIO(urllib.request.urlopen(req, timeout=60).read())).convert('RGB'))
    return np.array(Image.open(src).convert('RGB'))


class Faces:
    def __init__(self):
        import cv2
        self.cv2 = cv2
        if not os.path.exists(REC):
            print('downloading the face model (38 MB, once)...')
            urllib.request.urlretrieve(REC_URL, REC)
        self.rec = cv2.FaceRecognizerSF_create(REC, '')

    def find(self, img, min_h=0.07):
        cv2 = self.cv2; h, w = img.shape[:2]
        det = cv2.FaceDetectorYN_create(DET, '', (w, h), 0.7)
        bgr = cv2.cvtColor(img, cv2.COLOR_RGB2BGR)
        _, fs = det.detect(bgr)
        out = []
        for f in (fs if fs is not None else []):
            if f[3] < min_h * h: continue
            feat = self.rec.feature(self.rec.alignCrop(bgr, f))
            out.append((f[:4].astype(int).tolist(), feat))
        return out

    def score(self, a, b):
        return float(self.rec.match(a, b, self.cv2.FaceRecognizerSF_FR_COSINE))


def sheet(fr, refs):
    tw = 240; th = int(fr[0][1].shape[0] * tw / fr[0][1].shape[1]); cols = 6
    rows = (len(fr) + cols - 1) // cols
    rw = 200; rh = 260
    W = cols * (tw + 4); H = rows * (th + 22) + (rh + 30 if refs else 0)
    s = Image.new('RGB', (W, H), 'white'); d = ImageDraw.Draw(s)
    for j, (t, f) in enumerate(fr):
        x, y = j % cols * (tw + 4), j // cols * (th + 22)
        s.paste(Image.fromarray(f).resize((tw, th)), (x, y)); d.text((x + 4, y + th + 4), f'#{j + 1}  {t:.1f}s', fill='black')
    y0 = rows * (th + 22)
    for k, (name, img) in enumerate(refs):
        im = Image.fromarray(img); im.thumbnail((rw, rh)); s.paste(im, (k * (rw + 10), y0)); d.text((k * (rw + 10) + 4, y0 + rh + 6), f'CAST: {name}', fill='black')
    return s


def look_check(img, cast, names, extras, frames_=range(N)):
    who = '\n'.join(f'- {n}: {cast[n]["look"]}' + (f'. SIGNATURE (must match whenever visible): ' + '; '.join(cast[n]['must']) if cast[n].get('must') else '') for n in names) or '- nobody from the cast (no main characters should appear)'
    prompt = (("The top row is the start picture of one AI-generated shot of a drama (it will be animated next)." if len(frames_) == 1 else "The top rows are 12 frames, in time order, from one AI-generated shot of a drama.") + " The bottom row shows the saved "
              "portraits of the cast members who belong in this shot.\nCast in this shot:\n" + who + "\n\n"
              "Check every clearly visible person in every frame, INCLUDING people seen from behind, from the side or only "
              "partly (shoulder, back of the head): skin tone, hair, age, build and clothes must match one of the cast above.\n"
              "PROBLEMS (fail): a person who should be a cast member is a different person in any frame (different skin tone, "
              "hairstyle, age, build or face), a SIGNATURE feature of a cast member is clearly different or missing while that "
              "part of them is in view (compare with their portrait: e.g. a different haircut, or a missing apron), a cast member turns into someone else during the shot, or a prominent extra "
              "person appears who is not in the cast list" + (f" (allowed here: {extras})" if isinstance(extras, str) else " (small background people and crowds are allowed here)" if extras else "") + ".\n"
              "NOTES (do not fail): other clothes that differ from the description while every SIGNATURE feature matches, "
              "tiny slivers of people at the very edge, lighting changes, a face turned away, small blurry background people.\n"
              'Reply with JSON only: {"pass": true or false, "problems": ["frame #N: who is the wrong person and how", ...], '
              '"notes": ["minor things worth a look", ...]}. pass is true when problems is empty.')
    buf = io.BytesIO(); img.save(buf, 'JPEG', quality=86)
    body = json.dumps({'model': os.environ.get('QA_VISION_MODEL', 'anthropic/claude-sonnet-5.6'), 'temperature': 0,
                       'messages': [{'role': 'user', 'content': [{'type': 'text', 'text': prompt}, {'type': 'image_url',
                       'image_url': {'url': 'data:image/jpeg;base64,' + base64.b64encode(buf.getvalue()).decode()}}]}]}).encode()
    req = urllib.request.Request('https://openrouter.ai/api/v1/chat/completions', body, {'Content-Type': 'application/json',
          'Authorization': 'Bearer ' + os.environ.get('OPENROUTER_API_KEY', 'proxy-injected')})   # the proxy injects the real key
    txt = json.loads(urllib.request.urlopen(req, timeout=180).read())['choices'][0]['message']['content']
    j = json.loads(re.search(r'\{.*\}', txt, re.S).group(0))
    probs = [str(p) for p in j.get('problems', [])]
    return bool(j.get('pass')) and not probs, probs, [str(x) for x in j.get('notes', [])]


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('shots', nargs='+'); ap.add_argument('--cast', required=True)
    ap.add_argument('--plan', required=True); ap.add_argument('--out', default='castcheck'); ap.add_argument('--json')
    ap.add_argument('--name', help='plan key to use when checking a single file with another name')
    a = ap.parse_args()
    cast = json.load(open(a.cast)); plan = json.load(open(a.plan)); os.makedirs(a.out, exist_ok=True)
    refimg = {n: load_img(c['ref']) for n, c in cast.items()}
    F = Faces()
    reffeat = {}
    for n, img in refimg.items():
        fs = F.find(img, 0.05)
        if fs: reffeat[n] = max(fs, key=lambda x: x[0][3])[1]
        else: print(f'note: no face found in the {n} portrait; face matching skipped for {n}')
    report = {}; bad = 0
    for v in a.shots:
        key = a.name or os.path.splitext(os.path.basename(v))[0]
        p = plan.get(key, None)
        if p is None: print(f'{key}: not in the plan, skipped'); continue
        names = p if isinstance(p, list) else p.get('cast', []); extras = isinstance(p, dict) and p.get('extras', False)
        fr = frames(v, w=720)
        faces_need = p.get('faces', []) if isinstance(p, dict) else []
        seen = {}
        # 1. faces
        strangers, wrong = [], []
        for j, (t, f) in enumerate(fr):
            for box, feat in F.find(f, 0.025):
                sc = {n: F.score(feat, reffeat[n]) for n in reffeat}
                for n, x in sc.items():
                    if x >= 0.5: seen.setdefault(n, set()).add(j)
                if box[3] < 0.07 * f.shape[0]: continue   # small faces only count toward 'seen'
                inshot = max([sc[n] for n in names if n in sc] or [-1])
                if inshot >= 0.30: continue
                if extras and (isinstance(extras, str) or box[3] < 0.15 * f.shape[0]): continue   # background people / extras the script calls for
                other = {n: x for n, x in sc.items() if n not in names}
                bo = max(other, key=other.get) if other else None
                if bo and other[bo] >= 0.5 and other[bo] >= inshot + 0.15: wrong.append(f'frame #{j + 1}: face looks like {bo}, who is not in this shot')
                else: strangers.append(f'frame #{j + 1}: unmatched face at {box[:2]}')
        face_ok = len({x.split(':')[0] for x in wrong}) < min(3, len(fr))
        for n in faces_need:   # the plan says this person's face is visible in the shot: it must be recognizably them
            if len(seen.get(n, ())) < min(2, len(fr)): wrong.append(f'{n} should show their face in this shot, but no face matches {n} (a different person?)'); face_ok = False
        # 2. look
        img = sheet(fr, [(n, refimg[n]) for n in names]); img.save(f'{a.out}/{key}.jpg', quality=86)
        try: look_ok, probs, notes = look_check(img, cast, names, extras, fr)
        except Exception as e: look_ok, probs, notes = False, [f'could not run the look check ({str(e)[:80]}): look at {a.out}/{key}.jpg'], []
        ok = face_ok and look_ok; bad += not ok
        warns = strangers[:3] + notes[:3]
        rk = key if key not in report else f'{key} ({v})'
        report[rk] = {'pass': ok, 'faces': {'pass': face_ok, 'problems': wrong[:6], 'warnings': strangers[:6]},
                       'look': {'pass': look_ok, 'problems': probs[:6], 'notes': notes[:6]}, 'seen': sorted(n for n, fs in seen.items() if len(fs) >= min(2, len(fr))), 'sheet': f'{a.out}/{key}.jpg'}
        print(f"{'PASS' if ok else 'FAIL'} {key}: faces {'ok' if face_ok else 'FAIL'}, look {'ok' if look_ok else 'FAIL'}"
              + ('' if ok else ' | ' + '; '.join(wrong[:2] + probs[:3])) + (f"  (WARN: {'; '.join(warns)[:300]})" if warns else ''))
    if a.json: json.dump(report, open(a.json, 'w'), indent=1)
    print(f'CAST CHECK {"PASS" if not bad else "FAIL"} ({len(report) - bad}/{len(report)} shots)')
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
