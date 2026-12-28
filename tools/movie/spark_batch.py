#!/usr/bin/env python3
"""Create many Spark Studios pictures or clips at once on the owner's account (at-cost billing, like the studio itself).

Used for paid movie orders (Joseph, 2026-12-28: "Ok we deliver"): 54 scene pictures, then 54 clips.
Runs on the server through tools/marketing/ck.sh, so no keys come into the session.

  spark_batch.py start SPEC.json OUT.json   SPEC: [{"label","tool","model","prompt","shape","chars":[vault names],"photo":url,"secs"}]
                                            OUT: the same list with "id" and "status" added (appended if OUT exists)
  spark_batch.py poll OUT.json              advances every running job and fills in "status", "file", "error"
"""
import base64, json, os, subprocess, sys, tempfile

R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
STUDIO = '/home1/thrypjmy/public_html/appplanetusa/studio'
OWNER = 'loTjysFyvVtY'

START = r'''
require_once __DIR__ . '/lib.php';
$OWNER = '%s'; $spec = json_decode(base64_decode('%s'), true); $out = [];
$vault = []; foreach (st_user($OWNER)['chars'] ?? [] as $c) $vault[$c['name']] = $c;
foreach ($spec as $s) {
  $m = st_model($s['tool'], $s['model']); if (!$m) { $out[] = ['label' => $s['label'], 'id' => '', 'status' => 'failed', 'error' => 'no model']; continue; }
  $secs = st_secs($m, (int)($s['secs'] ?? 5)); [$price, $cost] = st_price($m, $secs); $price = max(1, $cost);
  $chars = []; foreach ($s['chars'] ?? [] as $n) if (isset($vault[$n])) $chars[] = st_char_ref($vault[$n]);
  $j = ['id' => st_id(12), 'uid' => $OWNER, 'tool' => $s['tool'], 'model' => $s['model'], 'kind' => ST_TOOLS[$s['tool']]['kind'],
    'prompt' => $s['prompt'], 'style' => $s['style'] ?? 'none', 'shape' => $s['shape'] ?? 'tall', 'photo' => $s['photo'] ?? '',
    'cost' => $price, 'wholesale' => $cost, 'secs' => $secs, 'after' => '', 'shots' => [], 'chars' => $chars, 'endpic' => '',
    'ext_url' => '', 'check' => false, 'voice' => $s['voice'] ?? '', 'voice_url' => '', 'speed' => 'normal', 'status' => 'new',
    'demo' => st_demo(), 'created' => date('c'), 'ip' => 'batch', 'free' => false];
  if ($j['voice'] !== '') { [$v, $vu] = st_pick_voice(st_user($OWNER), $j['voice']); $j['voice'] = $v; $j['voice_url'] = $vu; }
  $paid = st_credit($OWNER, -$price, $s['tool'] . ' with ' . $m['name'] . ' (batch ' . $s['label'] . ')', 'job:' . $j['id']);
  if (!$paid) { $out[] = ['label' => $s['label'], 'id' => '', 'status' => 'failed', 'error' => 'credits']; continue; }
  $j = st_submit($j); unset($j['photo']);
  if ($j['status'] === 'failed') { st_credit($OWNER, $price, 'refund: batch not accepted', 'refund:' . $j['id']); $j['refunded'] = true; }
  st_save_job($j);
  st_locked('credits', function () use ($OWNER, $j) { $x = st_user($OWNER); $x['jobs'][] = $j['id']; $x['jobs'] = array_slice($x['jobs'], -1000); st_save_user($x); });
  $out[] = ['label' => $s['label'], 'id' => $j['id'], 'status' => $j['status'], 'error' => (string)($j['error'] ?? ''), 'credits' => $price];
}
echo 'JSON:', json_encode($out), "\n";
'''

POLL = r'''
require_once __DIR__ . '/lib.php';
$out = [];
foreach (json_decode(base64_decode('%s'), true) as $id) {
  $j = st_job($id); if ($j && $j['status'] === 'running') $j = st_advance($id);
  $out[$id] = ['status' => (string)($j['status'] ?? 'missing'), 'file' => (string)($j['file'] ?? ''), 'error' => (string)($j['error'] ?? '')];
}
echo 'JSON:', json_encode($out), "\n";
'''


def run(body):
    with tempfile.NamedTemporaryFile('w', suffix='.php', delete=False) as f:
        f.write(body)
    try:
        r = subprocess.run(['bash', os.path.join(R, 'tools/marketing/ck.sh'), STUDIO, f.name], capture_output=True, text=True, timeout=900)
    finally:
        os.unlink(f.name)
    for line in r.stdout.splitlines():
        if line.startswith('JSON:'):
            return json.loads(line[5:])
    sys.exit('server said: ' + (r.stdout + r.stderr)[-800:])


def b64(x):
    return base64.b64encode(json.dumps(x).encode()).decode()


def main():
    cmd = sys.argv[1]
    if cmd == 'start':
        spec = json.load(open(sys.argv[2]))
        out = json.load(open(sys.argv[3])) if os.path.exists(sys.argv[3]) else []
        for i in range(0, len(spec), 20):   # 20 per server call keeps each call short
            got = run(START % (OWNER, b64(spec[i:i + 20])))
            for s, g in zip(spec[i:i + 20], got):
                out.append({**s, **g})
            json.dump(out, open(sys.argv[3], 'w'), indent=1)
        bad = [o['label'] for o in out if o['status'] == 'failed']
        print(f"started {len(spec)}, credits {sum(o.get('credits', 0) for o in out[-len(spec):])}, failed: {bad or 'none'}")
    elif cmd == 'poll':
        out = json.load(open(sys.argv[2]))
        ids = [o['id'] for o in out if o['id'] and o.get('status') not in ('done', 'failed')]
        for i in range(0, len(ids), 30):
            got = run(POLL % b64(ids[i:i + 30]))
            for o in out:
                if o['id'] in got:
                    o.update(got[o['id']])
        json.dump(out, open(sys.argv[2], 'w'), indent=1)
        c = {}
        for o in out:
            c[o['status']] = c.get(o['status'], 0) + 1
        print(c, 'failed:', [o['label'] + ' ' + o.get('error', '')[:80] for o in out if o['status'] == 'failed'] or 'none')


if __name__ == '__main__':
    main()
