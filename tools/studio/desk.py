#!/usr/bin/env python3
"""Spark Studios problem desk: the fixer's tool (runbook: docs/spark-studio/problem-desk/RUNBOOK.md).

  python3 tools/studio/desk.py list                 open desk entries (no customer emails)
  python3 tools/studio/desk.py check ID             download the video, run tools/video-qa/qa.py, print the result
  python3 tools/studio/desk.py fixsync ID SECONDS   move the sound SECONDS earlier (lips before voice), re-check, and
                                                    put the fixed file on the customer's creation (old file kept)
  python3 tools/studio/desk.py remake ID            create it again on the studio's cost (talking videos, real cost
                                                    at most LIMIT cents = Joseph's standing per-fix OK)
  python3 tools/studio/desk.py set ID STATUS "what was done"     STATUS: fixing | fixed | remade | ok | wont

Needs CPANEL_USER / CPANEL_TOKEN (as the other server helpers). Work files go to $DESK_WORK (default: a temp folder).
"""
import json, os, re, subprocess, sys, tempfile

R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
STUDIO = '/home1/thrypjmy/public_html/appplanetusa/studio'
LIMIT = 1100   # Joseph, 2026-12-26: "remakes up to 1,100 credits each" (our real cost, 1 credit = 1 cent)
WORK = os.environ.get('DESK_WORK') or os.path.join(tempfile.gettempdir(), 'desk-work')
os.makedirs(WORK, exist_ok=True)


def php(body):
    """Run a PHP snippet in the studio folder on the server; returns its output."""
    f = os.path.join(WORK, 'body.php')
    open(f, 'w').write("require_once __DIR__ . '/lib.php';\n" + body)
    return subprocess.run(['bash', os.path.join(R, 'tools/marketing/ck.sh'), STUDIO, f], capture_output=True, text=True).stdout


def entry(jid):
    out = php("$d = st_desk_read(); $e = $d[%s] ?? null; $j = st_job(%s);\n"
              "echo json_encode($e && $j ? ['desk' => $e, 'file' => (string)($j['file'] ?? ''), 'prompt' => (string)$j['prompt'], 'script' => (string)($j['script'] ?? ''),"
              " 'secs' => (int)($j['secs'] ?? 0), 'status' => $j['status'], 'model' => $j['model'], 'remade' => (string)($j['remade'] ?? '')] : null);"
              % (json.dumps(jid), json.dumps(jid)))
    try: return json.loads(out.strip().splitlines()[-1])
    except Exception: sys.exit('could not read entry: ' + out[-300:])


def spoken(e):
    """The exact words the video should say: the Ad Pack script, else the words in quotes in the prompt."""
    if e.get('script'): return e['script']
    q = re.findall(r'"([^"]{3,})"', e['prompt'])
    return ' '.join(q)


def download(e, jid):
    out = os.path.join(WORK, f'{jid}.mp4')
    url = 'https://appplanetusa.com/studio/m/' + os.path.basename(e['file'])
    r = subprocess.run(['node', os.path.join(R, 'tools/studio/dl.cjs'), url, out], capture_output=True, text=True,
                       env={**os.environ, 'NODE_PATH': subprocess.run(['npm', 'root', '-g'], capture_output=True, text=True).stdout.strip()})
    if 'status 200' not in r.stdout or os.path.getsize(out) < 1000: sys.exit('download failed: ' + r.stdout[-200:] + r.stderr[-200:])
    return out


def qa(path, words, tag):
    cmd = ['python3', os.path.join(R, 'tools/video-qa/qa.py'), path, '--out', os.path.join(WORK, tag)]
    if words: cmd += ['--talking', '--script', words]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=900)
    lines = [l for l in r.stdout.splitlines() if 'WARN:0' not in l]
    # Customer videos keep the AI maker's signed content label (C2PA, says the video is AI-made): never "fixed", so not counted.
    fails = [l for l in lines if l.startswith('FAIL') and 'hidden labels' not in l]
    return lines, fails


def main():
    if len(sys.argv) < 2: sys.exit(__doc__)
    cmd = sys.argv[1]
    if cmd == 'list':
        print(php("foreach (st_desk_read() as $e) if (in_array($e['status'], ['open', 'fixing'], true)) { $j = st_job($e['id']);"
                  " echo json_encode(['id' => $e['id'], 'by' => $e['by'] ?? 'auto', 'why' => $e['why'] ?? '', 'note' => $e['note'] ?? '', 'status' => $e['status'],"
                  " 'label' => $e['label'], 'model' => $e['model'], 'secs' => (int)($j['secs'] ?? 0), 'job' => $j['status'] ?? 'missing', 'remade' => (string)($j['remade'] ?? '')], JSON_UNESCAPED_SLASHES), \"\\n\"; }").strip() or '(desk is empty)')
    elif cmd == 'check':
        jid = sys.argv[2]; e = entry(jid); words = spoken(e)
        lines, fails = qa(download(e, jid), words, jid)
        print('\n'.join(lines)); print('WORDS:', words); print('RESULT:', 'PASS' if not fails else 'FAIL ' + ' | '.join(fails))
        print('LOOK AT:', os.path.join(WORK, jid, 'stills.jpg'), os.path.join(WORK, jid, 'lipsync.jpg'))
    elif cmd == 'fixsync':
        jid, sec = sys.argv[2], float(sys.argv[3]); e = entry(jid)
        src = os.path.join(WORK, f'{jid}.mp4')
        if not os.path.exists(src): src = download(e, jid)
        n = 1 + len([f for f in os.listdir(WORK) if f.startswith(f'{jid}_f') and f.endswith('.mp4')])
        out = os.path.join(WORK, f'{jid}_f{n}.mp4')
        # Video re-encoded, sound moved earlier. Re-encoding drops the AI service's signed content label (C2PA) and we can't
        # re-sign it, so the fixed file says plainly that it is AI-generated in its own tags.
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-ss', str(sec), '-i', src, '-map', '0:v', '-map', '1:a', '-map_metadata', '-1',
                        '-metadata', 'comment=AI-generated video, created with Spark Studios', '-metadata', 'description=AI-generated video',
                        '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out], check=True)
        lines, fails = qa(out, spoken(e), f'{jid}_f{n}')
        print('\n'.join(lines))
        if fails: sys.exit('still failing, not uploaded: ' + ' | '.join(fails))
        r = subprocess.run(['node', os.path.join(R, 'tools/cpanel/upload.mjs'), out], capture_output=True, text=True,
                           env={**os.environ, 'UPDIR': STUDIO + '/m', 'NODE_USE_ENV_PROXY': '1', 'NODE_EXTRA_CA_CERTS': '/root/.ccr/ca-bundle.crt'})
        print(r.stdout.strip()[-200:])
        name = os.path.basename(out)
        print(php("$id = %s; $new = %s; if (!is_file(st_pub_dir() . '/' . $new)) { echo \"upload missing\\n\"; exit; }\n"
                  "st_locked('job-' . $id, function () use ($id, $new) { $j = st_job($id); $j['file_prev'][] = $j['file']; $j['file'] = $new; $j['fixed'] = date('c'); st_save_job($j); });\n"
                  "st_desk_set($id, 'fixed', 'sound moved %.2fs earlier to match the lips; QA PASS; fixed file ' . $new); echo \"fixed\\n\";" % (json.dumps(jid), json.dumps(name), sec)).strip())
    elif cmd == 'remake':
        jid = sys.argv[2]
        print(php("$id = %s; $j = st_job($id); if (!$j) { echo \"missing\\n\"; exit; }\n"
                  "$m = st_model($j['tool'], $j['model']); [, $cost] = st_price($m, (int)($j['secs'] ?? 0));\n"
                  "if ($cost > %d) { echo \"over the limit: costs $cost, limit %d; ask Joseph\\n\"; exit; }\n"
                  "if (!empty($j['remade'])) { echo 'already remade as ' . $j['remade'] . \"\\n\"; exit; }\n"
                  "$res = st_remake(st_user($j['uid']), $id, 'desk');\n"
                  "if ($res['ok']) { st_desk_set($id, 'remade', 'created again on the studio (cost ' . $cost . '): ' . $res['job']['id']); echo 'remade as ', $res['job']['id'], \" cost $cost\\n\"; }\n"
                  "else echo 'remake failed: ', $res['error'], \"\\n\";" % (json.dumps(jid), LIMIT, LIMIT)).strip())
    elif cmd == 'set':
        jid, status, line = sys.argv[2], sys.argv[3], ' '.join(sys.argv[4:])
        if status not in ('fixing', 'fixed', 'remade', 'ok', 'wont', 'open'): sys.exit('bad status')
        print(php("echo st_desk_set(%s, %s, %s) ? \"saved\\n\" : \"not found\\n\";" % (json.dumps(jid), json.dumps(status), json.dumps(line))).strip())
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
