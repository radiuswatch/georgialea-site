#!/usr/bin/env python3
"""Listing video tours: automatic builder helper (Joseph 2026-12-17: "Yes automate it but I still have to approve them").
Used by RUNBOOK.md. Talks to the server only through tools/cpanel/cpanel.sh (text) and tools/cpanel/upload.mjs (binary).
Never prints customer emails (listing-videos.json holds them; only the fields below are shown).

  tours.py pending              paid orders waiting for a build: plan members first (same day), then oldest first
  tours.py fetch OID DIR        DIR/photo-N.jpg, DIR/music.mp3 (or own file), headshot/logo, DIR/job.json (for tour.py),
                                DIR/clips.json (one camera-move request per photo, prompts to finish by looking at each photo)
  tours.py build DIR            runs tour.py (+ qr.py for member kit orders) in DIR and checks every output file
  tours.py upload OID DIR       uploads the finished files into the order folder (kit files first, the two tours last).
                                The server's 5-minute check then moves the order to "review" and emails Joseph to approve.
"""
import base64, json, os, pathlib, re, shutil, subprocess, sys

REPO = pathlib.Path(__file__).resolve().parents[2]
HERE = pathlib.Path(__file__).resolve().parent
PD = '/home1/thrypjmy/portal-data'
MUSIC_URL = 'https://appplanetusa.com/listing-video/music/'
CA = '/root/.ccr/ca-bundle.crt'

# One 5 s camera move per photo, made in Spark Studios (grok, wide; 35 studio credits each, 2026-12-24).
CLIP_MODEL = {'model': 'grok_video_v15_lite', 'resolution': '720p', 'duration': 5, 'aspect_ratio': '16:9'}
PROMPT = ("Real estate video tour shot on a gimbal. Camera move: {move}. The room and everything in it stays exactly as in the photo: "
          "no objects appear, disappear, move or change shape, walls and lines stay straight. Only gentle natural motion like leaves "
          "or curtains swaying slightly. No people, no animals, no text. Calm, steady, cinematic, bright daylight.")
KIT_FILES = ['mls', 'listed', 'open', 'sold']


def sh(cmd: str) -> str:
    return subprocess.run(['bash', '-c', f'source {REPO}/tools/cpanel/cpanel.sh >/dev/null 2>&1; {cmd}'],
                          capture_output=True, text=True, check=True).stdout


def data() -> dict:
    raw = sh(f'cp_get {PD} listing-videos.json 2>/dev/null || true').strip()
    try:
        return json.loads(raw) if raw.startswith('{') else {}
    except json.JSONDecodeError:
        return {}


def files(oid: str) -> set:
    out = sh(f'cp_list {PD}/listing-videos/{oid} 2>/dev/null || true')
    return {ln.split()[-1] for ln in out.splitlines() if ln.strip()}


def get_b64(oid: str, name: str, dest: pathlib.Path) -> bool:
    raw = sh(f'cp_get {PD}/listing-videos/{oid} {name}.b64 2>/dev/null || true').strip()
    if not raw:
        return False
    dest.write_bytes(base64.b64decode(raw)); return True


def pending():
    D = data(); out = []
    for oid, x in D.get('orders', {}).items():
        if x.get('status') not in ('paid', 'building'):
            continue
        have = files(oid)
        photos = [os.path.basename(p) for p in x.get('photos', [])]
        out.append({'id': oid, 'paid_at': x.get('paid_at', x.get('created', '')), 'address': x.get('address', ''),
                    'photos': len(photos), 'kit': bool(x.get('kit')), 'trial': bool(x.get('trial')),
                    'music': x.get('music', ''), 'style': x.get('style', 'blur'), 'hours': 12 if x.get('kit') else 24,
                    'redo_note': x.get('redo_note', ''), 'redo': any(f.startswith('rejected-') for f in have),
                    'files_ready': all(p + '.b64' in have for p in photos) and 'order.json' in have})
    for o in sorted(out, key=lambda o: (not o['kit'], o['paid_at'])):   # plan members first (same day), then oldest first
        print(json.dumps(o))


def fetch(oid: str, d: pathlib.Path):
    d.mkdir(parents=True, exist_ok=True)
    o = json.loads(sh(f'cp_get {PD}/listing-videos/{oid} order.json'))
    photos = []
    for i, p in enumerate(o['photos']):
        dest = d / f'photo-{i + 1}{pathlib.Path(p).suffix.lower() or ".jpg"}'
        if not get_b64(oid, os.path.basename(p), dest):
            sys.exit(f'{p}: the private copy is not there yet (the 5-minute check writes it). Try again next run.')
        photos.append(dest.name)
    music = ''
    if o.get('music') == 'own' and o.get('own_music'):
        dest = d / ('own-' + os.path.basename(o['own_music']))
        music = dest.name if get_b64(oid, os.path.basename(o['own_music']), dest) else ''
        if not music:
            sys.exit('own music: the private copy is not there yet. Try again next run.')
    elif o.get('music') and o['music'] != 'none':
        if not re.fullmatch(r'[a-z0-9-]+', o['music']):
            sys.exit('odd music key')
        # curl, not urllib: the site firewall answers Python's and bare browser names with 406
        subprocess.run(['curl', '-sf', '-m', '90', '-o', str(d / 'music.mp3'), MUSIC_URL + o['music'] + '.mp3'], check=True)
        music = 'music.mp3'
    extra = {}
    for k in ('headshot', 'logo'):
        if o.get('kit') and o.get(k):
            dest = d / f'{k}{pathlib.Path(o[k]).suffix.lower() or ".jpg"}'
            if get_b64(oid, os.path.basename(o[k]), dest):
                extra[k] = dest.name
    labels = list(o.get('labels') or [])
    rooms = [(labels[i] if i < len(labels) and labels[i].strip() else ('Welcome Home' if i == 0 else '')) for i in range(len(photos))]
    job = {'slug': o['slug'], 'address': o['address'], 'city': o['city'], 'price': o['price'], 'facts': o['facts'],
           'agent': {'name': o['agent'], 'brokerage': o['brokerage'], 'phone': o['phone']}, 'music': music,
           'style': o.get('style', 'blur'), 'clips': [[f'clips/c{i}.mp4', rooms[i]] for i in range(len(photos))],
           'sample': bool(o.get('sample')), 'watermark': bool(o.get('watermark')), 'kit': bool(o.get('kit')),
           'tour_url': o.get('tour_url', ''), **extra}
    (d / 'job.json').write_text(json.dumps(job, indent=1, ensure_ascii=False))
    (d / 'clips').mkdir(exist_ok=True)
    req = [{'index': i, 'photo': photos[i], 'room': rooms[i], 'params': {**CLIP_MODEL, 'medias': [{'value': '<media id of ' + photos[i] + '>', 'role': 'start_image'}],
                                                                        'prompt': PROMPT.format(move='<slow smooth push in toward ...>')}} for i in range(len(photos))]
    (d / 'clips.json').write_text(json.dumps(req, indent=1, ensure_ascii=False))
    print(json.dumps({'id': oid, 'photos': photos, 'music': music or 'none', 'style': job['style'], 'kit': job['kit'],
                      'watermark': job['watermark'], 'notes': o.get('notes', ''), 'rooms': rooms, 'credits': 35 * len(photos)}))


def probe(f):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_name,profile,pix_fmt,width,height:format=duration',
                        '-of', 'json', f], capture_output=True, text=True, check=True)
    return json.loads(r.stdout)


def build(d: pathlib.Path):
    job = json.loads((d / 'job.json').read_text())
    missing = [c for c, _ in job['clips'] if not (d / c).is_file()]
    if missing:
        sys.exit('missing clips: ' + ', '.join(missing))
    subprocess.run([sys.executable, str(HERE / 'tour.py'), 'job.json'], cwd=d, check=True)
    if job.get('kit'):
        subprocess.run([sys.executable, str(HERE / 'qr.py'), 'job.json'], cwd=d, check=True)
    names = ['phone', 'wide'] + (KIT_FILES if job.get('kit') else [])
    for n in names:
        f = d / f"{job['slug']}-tour-{n}.mp4"
        p = probe(str(f)); v = [s for s in p['streams'] if s.get('width')][0]
        tags = f.read_bytes().count(b'Lavc') + f.read_bytes().lower().count(b'higgsfield')
        print(n, f"{float(p['format']['duration']):.1f}s", v['width'], 'x', v['height'], v.get('profile'), v.get('pix_fmt'),
              f'{f.stat().st_size // 1048576} MB', 'OK' if tags == 0 and v.get('pix_fmt') == 'yuv420p' else 'PROBLEM: tags or format')
    if job.get('kit'):
        print('qr', 'OK' if (d / f"{job['slug']}-qr.png").is_file() else 'MISSING')


def upload(oid: str, d: pathlib.Path):
    job = json.loads((d / 'job.json').read_text()); up = d / 'up'
    shutil.rmtree(up, ignore_errors=True); up.mkdir()
    order = (KIT_FILES if job.get('kit') else []) + ['phone', 'wide']   # the two tours last: the server waits for them
    for n in order:
        shutil.copy(d / f"{job['slug']}-tour-{n}.mp4", up / f'tour-{n}.mp4')
    if job.get('kit'):
        shutil.copy(d / f"{job['slug']}-qr.png", up / 'qr.png')
    env = dict(os.environ, UPDIR=f'{PD}/listing-videos/{oid}', NODE_USE_ENV_PROXY='1', NODE_EXTRA_CA_CERTS=CA)
    names = (['qr.png'] if job.get('kit') else []) + [f'tour-{n}.mp4' for n in order]
    for n in names:
        subprocess.run(['node', str(REPO / 'tools/cpanel/upload.mjs'), str(up / n)], env=env, check=True)
    have = files(oid)
    print('uploaded:', ', '.join(n for n in names if n in have) or 'NOTHING', '| missing:', ', '.join(n for n in names if n not in have) or 'none')


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['pending']:
        pending()
    elif a[:1] == ['fetch'] and len(a) == 3:
        fetch(a[1], pathlib.Path(a[2]))
    elif a[:1] == ['build'] and len(a) == 2:
        build(pathlib.Path(a[1]))
    elif a[:1] == ['upload'] and len(a) == 3:
        upload(a[1], pathlib.Path(a[2]))
    else:
        sys.exit(__doc__)
