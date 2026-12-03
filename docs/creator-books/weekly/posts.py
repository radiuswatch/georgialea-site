#!/usr/bin/env python3
"""Weekly books: schedule a week's New Release promos (Admin -> Creators posts, sent by the Posting Agent at their time, New York).
  posts.py weeks/w01-posts.json <video dir>
For each post: the video goes into that creator's Library (portal-data/creators/<id>.mp4 + .poster.jpg, numbered) and the
gallery folder /ai-creators/<creator>/, then an approved ("scheduled") post is added. Backs up creators.json first, re-checks
the server copy is unchanged before saving, and skips posts already there (same creator, date, time and video name)."""
import datetime, json, os, secrets, subprocess, sys, pathlib
sys.path.insert(0, os.path.dirname(__file__))
from release import sh, upload, PD   # noqa: E402

GAL = '/home1/thrypjmy/public_html/appplanetusa/ai-creators'
NAMES = {'zuri': 'Zuri', 'darius': 'Darius', 'elena': 'Elena', 'solomon': 'Solomon'}


def main(cfg_path, vdir):
    cfg = json.load(open(cfg_path)); vdir = pathlib.Path(vdir); out = vdir / 'post-work'; out.mkdir(exist_ok=True)
    C = json.loads(sh(f'cp_get {PD} creators.json'))
    tag = datetime.date.today().isoformat(); bk = out / f'creators-{tag}-before-weekly-posts.json'
    bk.write_text(json.dumps(C, ensure_ascii=False, indent=4)); upload('/home1/thrypjmy/site-backups', bk)
    now = datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0).isoformat()
    no = max(m.get('no', 0) for m in C['media'].values())
    for who, plan in cfg['schedule'].items():
        for item, at in plan:
            src = vdir / cfg['videos'][item]; name = cfg['names'][item]
            if any(p['creator'] == who and p['date'] == cfg['date'] and p['time'] == at and any(C['media'].get(m, {}).get('name') == name for m in p['media'])
                   for p in C['posts'].values()):
                print(who, at, item, 'already scheduled'); continue
            mid = secrets.token_hex(5); assert mid not in C['media']
            v = out / f'{mid}.mp4'; v.write_bytes(src.read_bytes())
            poster = out / f'{mid}.poster.jpg'
            subprocess.run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-y', '-i', str(v), '-frames:v', '1', '-q:v', '3', str(poster)], check=True)
            upload(f'{PD}/creators', v, poster)
            g = out / f'{item}-new-release.mp4'
            if not g.exists(): g.write_bytes(src.read_bytes())
            gj = out / f'{item}-new-release.jpg'
            if not gj.exists(): gj.write_bytes(poster.read_bytes())
            upload(f'{GAL}/{who}', g, gj)
            no += 1
            C['media'][mid] = {'id': mid, 'creator': who, 'name': name, 'stored': f'{mid}.mp4', 'kind': 'video',
                               'tags': f'new release, book, {item[:-2]}, weekly', 'size': v.stat().st_size, 'added': now, 'no': no}
            own = item.startswith(who)
            cap = cfg['own'][item] if own else cfg['friend'][item].replace('{me}', NAMES[who])
            pid = secrets.token_hex(5); assert pid not in C['posts']
            C['posts'][pid] = {'id': pid, 'creator': who, 'date': cfg['date'], 'time': at, 'platforms': cfg['platforms'][who], 'type': 'product',
                               'caption': cap, 'media': [mid], 'ai_label': True, 'note': cfg['note'], 'status': 'scheduled', 'created': now,
                               'log': [{'at': now, 'what': 'created'}, {'at': now, 'what': 'approved automatically (weekly books plan, Joseph 2026-12-02)'}]}
            print(who, cfg['date'], at, item, '-> library #%d, post %s' % (no, pid))
    if json.loads(sh(f'cp_get {PD} creators.json')) != json.loads(bk.read_text()):
        sys.exit('creators.json changed on the server meanwhile; files are up, re-run to add the posts')
    d = out / 'save'; d.mkdir(exist_ok=True); f = d / 'creators.json'
    f.write_text(json.dumps(C, ensure_ascii=False, indent=4)); upload(PD, f)
    if json.loads(sh(f'cp_get {PD} creators.json')) != C:
        sys.exit('creators.json did not save correctly')
    print('saved creators.json')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
