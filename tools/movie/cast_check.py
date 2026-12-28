#!/usr/bin/env python3
"""Cast check for movie clips: catches strangers who walk into a shot and faces that change (2026-12-28, Shopify #1004).

The video tool sometimes adds people, kids or dogs who were never in the scene picture. qa.py cannot see that, so this runs
the same vision check Mini Dramas uses (studio/drama.php st_drama_cast_check) on every clip:
6 frames of the clip + the approved scene picture -> "is anyone or any animal here who is not in the picture?"

    python3 tools/movie/cast_check.py FOLDER LABELS.json [c01 c02 ...]

FOLDER    holds cut/cNN.mp4 (the clips as they will go into the movie)
LABELS    JSON list: [{"n": "01", "ref": "https://.../approved-picture.jpg", "action": "what happens"}, ...]
Prints one line per clip: "cNN PASS" or "cNN FAIL <problems>", and "CAST CHECK PASS" / "CAST CHECK FAIL" at the end.
Exit code 1 when any clip fails. A FAIL is looked at by eye; a real one is remade or trimmed to its clean part.
The sheets go up through tools/studio/share.sh (short-lived folder) and are deleted right after.
"""
import base64, json, os, subprocess, sys, tempfile

R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RULES = ('You check one shot of an AI-made family movie for casting mistakes. Picture 1 is 6 frames of the 5-second shot in order. '
         'Picture 2 is the approved first frame: exactly who belongs in this shot. Reply with JSON only: {"pass":true or false,"problems":["..."]}. '
         'PROBLEM (pass false): any person, child, adult, animal or dog in picture 1 that is not in picture 2, even small, at the edge, in the '
         'background or seen from behind; or a person whose face clearly changes into someone else. Characters from picture 2 moving, turning '
         'or leaving the frame are fine. A tiny faraway figure is still a problem.')
PHP = r'''require_once __DIR__ . '/lib.php'; require_once __DIR__ . '/drama.php';
$items = json_decode(base64_decode('%s'), true); $rules = base64_decode('%s');
foreach ($items as $it) {
  $r = st_fal('POST', 'https://fal.run/fal-ai/any-llm/vision', ['model' => ST_DRAMA_LLM, 'system_prompt' => $rules, 'prompt' => 'What happens: ' . $it['action'], 'image_urls' => [$it['sheet'], $it['ref']], 'reasoning' => true]);
  $out = (string)($r['body']['output'] ?? ''); preg_match('/\{.*\}/s', $out, $mm);
  echo 'JSON:', json_encode(['n' => $it['n'], 'code' => $r['code'], 'out' => $mm[0] ?? substr($out, 0, 300)]), "\n";
}
'''


def sheet(clip, out, tmp):
    d = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', clip], capture_output=True, text=True).stdout or 5)
    fr = []
    for k in range(6):
        f = os.path.join(tmp, f'f{k}.jpg')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{d * (k + 0.5) / 6:.2f}', '-i', clip, '-frames:v', '1', '-vf', 'scale=360:-2', f], check=True)
        fr.append(f)
    subprocess.run(['montage'] + fr + ['-tile', '3x2', '-geometry', '360x640+4+4', out], check=True)


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    folder, labels = sys.argv[1], json.load(open(sys.argv[2]))
    want = set(a.lstrip('c') for a in sys.argv[3:])
    items = [x for x in labels if not want or x['n'] in want]
    tmp = tempfile.mkdtemp()
    files = []
    for x in items:
        out = os.path.join(tmp, f"c{x['n']}.jpg"); sheet(os.path.join(folder, 'cut', f"c{x['n']}.mp4"), out, tmp); files.append(out)
    up = subprocess.run(['bash', 'tools/studio/share.sh', 'up'] + files, cwd=R, capture_output=True, text=True).stdout.split()
    key = [w for w in up if len(w) == 24 and not w.startswith('http')][0]
    urls = {u.rsplit('/', 1)[1][1:].split('.')[0]: u for u in up if u.startswith('https')}
    bad = 0
    try:
        for k in range(0, len(items), 14):
            chunk = [dict(x, sheet=urls[x['n']]) for x in items[k:k + 14]]
            body = os.path.join(tmp, 'cc.php')
            open(body, 'w').write(PHP % (base64.b64encode(json.dumps(chunk).encode()).decode(), base64.b64encode(RULES.encode()).decode()))
            res = subprocess.run(['bash', 'tools/marketing/ck.sh', '/home1/thrypjmy/public_html/appplanetusa/studio', body], cwd=R, capture_output=True, text=True).stdout
            for line in res.splitlines():
                if not line.startswith('JSON:'):
                    continue
                r = json.loads(line[5:])
                try:
                    v = json.loads(r['out'])
                except Exception:
                    v = None
                if r['code'] != 200 or not isinstance(v, dict) or 'pass' not in v:
                    print(f"c{r['n']} NOT CHECKED (try again)"); bad += 1
                elif v['pass']:
                    print(f"c{r['n']} PASS")
                else:
                    print(f"c{r['n']} FAIL " + ' | '.join(map(str, v.get('problems', [])))); bad += 1
    finally:
        subprocess.run(['bash', 'tools/studio/share.sh', 'rm', key], cwd=R, capture_output=True)
    print('CAST CHECK ' + ('FAIL' if bad else 'PASS'))
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
