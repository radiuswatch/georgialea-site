#!/usr/bin/env python3
"""Spark Studios problem desk: the fixer's tool (runbook: docs/spark-studio/problem-desk/RUNBOOK.md).

  python3 tools/studio/desk.py list                 open desk entries (no customer emails)
  python3 tools/studio/desk.py check ID             download the video, run tools/video-qa/qa.py, print the result
  python3 tools/studio/desk.py fixsync ID SECONDS   move the sound SECONDS earlier (lips before voice), re-check, and
                                                    put the fixed file on the customer's creation (old file kept)
  python3 tools/studio/desk.py remake ID            create it again on the studio's cost (talking videos, real cost
                                                    at most LIMIT cents = Joseph's standing per-fix OK). Refused unless
                                                    the latest `check` of this video registered a FAIL.
  python3 tools/studio/desk.py reject ID            the check found nothing wrong: close it and leave the customer a note
                                                    on the creation listing what passed (no free redo)
  python3 tools/studio/desk.py set ID STATUS "what was done"     STATUS: fixing | ok | wont  (ok = auto check passed)

Joseph, 2026-12-26: "only honor a redo if the system flags that something with the video is off ... if not redo is rejected
with the note why". The tool's own FAIL lines are the only grounds for a fix or a free redo.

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
              "echo json_encode($e && $j ? ['desk' => $e, 'file' => (string)($j['file'] ?? ''), 'prompt' => (string)$j['prompt'], 'script' => ($j['tool'] ?? '') === 'rocket' ? (string)$j['prompt'] : (string)($j['script'] ?? ''), 'tool' => (string)($j['tool'] ?? ''), 'endtext' => (string)($j['endtext'] ?? ''), 'headline' => (string)($j['headline'] ?? ''),"
              " 'secs' => (int)($j['secs'] ?? 0), 'status' => $j['status'], 'model' => $j['model'], 'remade' => (string)($j['remade'] ?? ''),"
              " 'shape' => ($j['tool'] ?? '') === 'rocket' ? ST_RK_SIZES[$j['size'] ?? 'tall'][3] : (string)($j['shape'] ?? ''), 'used' => st_redo_used($j), 'chars' => array_values(array_map(fn($c) => ['name' => (string)($c['name'] ?? ''), 'url' => (string)($c['url'] ?? '')], (array)($j['chars'] ?? [])))] : null);"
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


def refs(e, jid):
    """The job's character and product pictures (the Brand Vault pictures it was created from), downloaded for the picture check."""
    out = []
    for i, c in enumerate(e.get('chars') or []):
        if not c.get('url', '').startswith('https://appplanetusa.com/studio/m/'): continue
        p = os.path.join(WORK, f'{jid}_ref{i}' + os.path.splitext(c['url'])[1])
        if not os.path.exists(p):
            subprocess.run(['node', os.path.join(R, 'tools/studio/dl.cjs'), c['url'], p], capture_output=True, text=True,
                           env={**os.environ, 'NODE_PATH': subprocess.run(['npm', 'root', '-g'], capture_output=True, text=True).stdout.strip()})
        if os.path.exists(p) and os.path.getsize(p) > 1000: out.append(f"{c['name'] or 'character'}={p}")
    return out


def qa(path, words, tag, e=None, jid=''):
    """qa.py with everything we know: the exact words (lip sync, words), and the picture check against the customer's request,
    their character/product pictures and tools/video-qa/known-mistakes.md (every mistake we've run into)."""
    cmd = ['python3', os.path.join(R, 'tools/video-qa/qa.py'), path, '--out', os.path.join(WORK, tag), '--look']
    if words: cmd += ['--talking', '--script', words]
    if e:
        if e.get('tool') == 'rocket':   # a Rocket ad: the person says the words, and the ad ends on the person's own end text
            exp = 'A short selfie-style video ad: one person talks to the camera and says: "' + e['prompt'][:900] + '"'
            if e.get('endtext'): exp += ' For the last 3 seconds the text "' + e['endtext'] + '" is written on screen (the ad\'s end text, wanted).'
            cmd += ['--expect', exp]
        elif e.get('prompt'): cmd += ['--expect', e['prompt'][:1200]]
        if e.get('shape') in ('tall', 'wide', 'square'): cmd += ['--shape', e['shape']]
        for x in refs(e, jid): cmd += ['--ref', x]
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
        lines, fails = qa(download(e, jid), words, jid, e, jid)
        print('\n'.join(lines)); print('WORDS:', words); print('RESULT:', 'PASS' if not fails else 'FAIL ' + ' | '.join(fails))
        print('LOOK AT:', *(os.path.join(WORK, jid, x) for x in ('stills.jpg', 'lipsync.jpg', 'story.jpg')))
        passed = [l.split(':')[0][5:] for l in lines if l.startswith('PASS')]
        json.dump({'fails': fails, 'passed': passed}, open(os.path.join(WORK, f'{jid}.result.json'), 'w'))
    elif cmd == 'fixsync':
        jid, sec = sys.argv[2], float(sys.argv[3])
        rf = os.path.join(WORK, f'{jid}.result.json')
        if not os.path.exists(rf) or not any('lip sync' in f for f in json.load(open(rf))['fails']): sys.exit('run `check` first: fixsync needs a lip sync FAIL')
        e = entry(jid)
        if e.get('used'): sys.exit('this item already had its one free redo (fixed, redone, turned down, or it is a redo): use `reject`')
        src = os.path.join(WORK, f'{jid}.mp4')
        if not os.path.exists(src): src = download(e, jid)
        n = 1 + len([f for f in os.listdir(WORK) if f.startswith(f'{jid}_f') and f.endswith('.mp4')])
        out = os.path.join(WORK, f'{jid}_f{n}.mp4')
        # Video re-encoded, sound moved earlier. We add no labels of our own to customers' files (Joseph, 2026-12-26: labeling
        # their content is the customer's responsibility). Re-encoding drops the AI service's own signed label as a side effect.
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-ss', str(sec), '-i', src, '-map', '0:v', '-map', '1:a', '-map_metadata', '-1',
                        '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out], check=True)
        lines, fails = qa(out, spoken(e), f'{jid}_f{n}', e, jid)
        print('\n'.join(lines))
        if fails: sys.exit('still failing, not uploaded: ' + ' | '.join(fails))
        r = subprocess.run(['node', os.path.join(R, 'tools/cpanel/upload.mjs'), out], capture_output=True, text=True,
                           env={**os.environ, 'UPDIR': STUDIO + '/m', 'NODE_USE_ENV_PROXY': '1', 'NODE_EXTRA_CA_CERTS': '/root/.ccr/ca-bundle.crt'})
        print(r.stdout.strip()[-200:])
        name = os.path.basename(out)
        print(php("$id = %s; $new = %s; if (!is_file(st_pub_dir() . '/' . $new)) { echo \"upload missing\\n\"; exit; }\n"
                  "st_locked('job-' . $id, function () use ($id, $new) { $j = st_job($id); $j['file_prev'][] = $j['file']; $j['file'] = $new; $j['fixed'] = date('c'); st_save_job($j); });\n"
                  "st_desk_close($id, 'fixed', 'sound moved %.2fs earlier to match the lips; QA PASS; fixed file ' . $new,"
                  " 'Our check found the voice slightly out of time with the lips. We fixed the timing; this is the fixed video.'); echo \"fixed\\n\";" % (json.dumps(jid), json.dumps(name), sec)).strip())
    elif cmd == 'remake':
        jid = sys.argv[2]
        rf = os.path.join(WORK, f'{jid}.result.json')
        if not os.path.exists(rf): sys.exit('run `check` first: a redo needs a problem the check registered')
        res = json.load(open(rf))
        if not res['fails']: sys.exit('the check found nothing wrong: no redo (use `reject`)')
        why = '; '.join(f.split(':', 1)[1].strip() for f in res['fails'])[:200]
        if entry(jid).get('used'): sys.exit('this item already had its one free redo: use `reject`')
        print(php("$id = %s; $j = st_job($id); if (!$j) { echo \"missing\\n\"; exit; }\n"
                  "if ($j['tool'] === 'rocket') $cost = st_rk_remake_cost($j); else { $m = st_model($j['tool'], $j['model']); [, $cost] = st_price($m, (int)($j['secs'] ?? 0)); }\n"
                  "if ($cost > %d) { echo \"over the limit: costs $cost, limit %d; ask Joseph\\n\"; exit; }\n"
                  "if (!empty($j['remade'])) { echo 'already remade as ' . $j['remade'] . \"\\n\"; exit; }\n"
                  "$res = st_remake(st_user($j['uid']), $id, 'desk');\n"
                  "if ($res['ok']) { st_desk_close($id, 'remade', 'check failed (' . %s . '); created again on the studio (cost ' . $cost . '): ' . $res['job']['id'],"
                  " 'Our check found a problem with this video, so we are creating it again for free. The new one shows up first in Your creations.'); echo 'remade as ', $res['job']['id'], \" cost $cost\\n\"; }\n"
                  "else echo 'remake failed: ', $res['error'], \"\\n\";" % (json.dumps(jid), LIMIT, LIMIT, json.dumps(why))).strip())
    elif cmd == 'reject':
        jid = sys.argv[2]
        rf = os.path.join(WORK, f'{jid}.result.json')
        if not os.path.exists(rf): sys.exit('run `check` first')
        res = json.load(open(rf))
        used = entry(jid).get('used')
        if res['fails'] and not used: sys.exit('the check registered a problem: fix or remake it instead')
        names = {'lip sync': 'lip sync', 'silent mouth': 'mouth at rest in pauses', 'words': 'spoken words', 'face steady': 'face stays the same',
                 'jumps': 'no glitches or jumps', 'flashes': 'no flashes', 'basics': 'picture and sound', 'clipping': 'clear sound'}
        ok = [names[p] for p in res['passed'] if p in names]
        note = ('This creation already had its one free redo. To change it, use Fix it to create a new version.' if used else
                'We checked this video and it passed: ' + ', '.join(ok) + '. A free redo is only given when our check finds a problem. '
                'To change the look or the words, use Fix it to create a new version.')
        print(php("echo st_desk_close(%s, 'rejected', %s, %s) ? \"rejected with note\\n\" : \"not found\\n\";"
                  % (json.dumps(jid), json.dumps('check passed, no redo: ' + ', '.join(res['passed'])), json.dumps(note))).strip())
        print('NOTE:', note)
    elif cmd == 'set':
        jid, status, line = sys.argv[2], sys.argv[3], ' '.join(sys.argv[4:])
        if status not in ('fixing', 'ok', 'wont', 'open'): sys.exit('bad status (fixes, redos and rejections have their own commands)')
        print(php("echo st_desk_set(%s, %s, %s) ? \"saved\\n\" : \"not found\\n\";" % (json.dumps(jid), json.dumps(status), json.dumps(line))).strip())
    else:
        sys.exit(__doc__)


if __name__ == '__main__':
    main()
