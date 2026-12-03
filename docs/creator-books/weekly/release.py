#!/usr/bin/env python3
"""Weekly creator books (Joseph 2026-12-02: "release a new book every week for each creator for the next 3 months").
Puts one week's books on the server: PDF -> creator Library (portal-data/creators/<id>.pdf + creators.json media, numbered),
store item (creator-store.json, hidden until its Wednesday release date) + cover + 5-page preview (pages 1,2,3,5,8,
900 px wide, "PREVIEW" badge on every page but the cover, same as Admin's "Make preview").

  release.py prepare week.json OUTDIR   -> renders cover/preview JPEGs into OUTDIR (look at them)
  release.py upload  week.json OUTDIR   -> backs up both JSON files, uploads files, adds media + items (no-op if already there)

week.json: {"released": "2026-12-09", "books": [{"item": "zuriw1", "creator": "zuri", "pdf": "path.pdf", "name": ..., "sub": ...,
            "price": "$9.99", "bullets": [...], "cats": [...], "libname": "zuri-....pdf"}]}
"""
import json, os, secrets, subprocess, sys, pathlib
from PIL import Image, ImageDraw, ImageFont

REPO = pathlib.Path(__file__).resolve().parents[3]
PD = '/home1/thrypjmy/portal-data'
ENV = dict(os.environ, NODE_USE_ENV_PROXY='1', NODE_EXTRA_CA_CERTS='/root/.ccr/ca-bundle.crt')


def sh(cmd):
    return subprocess.run(['bash', '-c', f'source {REPO}/tools/cpanel/cpanel.sh >/dev/null 2>&1; {cmd}'],
                          capture_output=True, text=True, check=True).stdout


def upload(updir, *files):
    r = subprocess.run(['node', str(REPO / 'tools/cpanel/upload.mjs'), *map(str, files)], env=dict(ENV, UPDIR=updir),
                       capture_output=True, text=True)
    ok = r.stdout.count('uploaded ')
    if ok != len(files):
        sys.exit(f'upload to {updir} failed: {r.stdout[-400:]} {r.stderr[-400:]}')


def page_jpg(pdf, n, out, badge):
    tmp = out.with_name(out.stem + '-raw')   # pdftoppm adds .jpg; must not be the output's own name
    subprocess.run(['pdftoppm', '-f', str(n), '-l', str(n), '-r', '150', '-jpeg', '-singlefile', str(pdf), str(tmp)], check=True)
    im = Image.open(str(tmp) + '.jpg').convert('RGB')
    im = im.resize((900, round(im.height * 900 / im.width)), Image.LANCZOS)
    if badge:
        d = ImageDraw.Draw(im, 'RGBA'); w = im.width
        d.rectangle((w - 150, 14, w - 14, 48), fill=(0, 0, 0, 140))
        d.text((w - 124, 38), 'PREVIEW', font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 18), fill='white', anchor='ls')
    im.save(out, 'JPEG', quality=78); os.remove(str(tmp) + '.jpg')


def prepare(wk, out):
    out.mkdir(parents=True, exist_ok=True)
    for b in wk['books']:
        iid, pdf = b['item'], REPO / b['pdf']
        for k, n in enumerate((1, 2, 3, 5, 8), 1):
            page_jpg(pdf, n, out / f'prev-{iid}-{k}.jpg', n > 1)
        page_jpg(pdf, 1, out / f'item-{iid}.jpg', False)
        pages = int(subprocess.run(['pdfinfo', str(pdf)], capture_output=True, text=True).stdout.split('Pages:')[1].split()[0])
        print(iid, pages, 'pages', pdf.stat().st_size // 1024, 'KB')


def upload_week(wk, out):
    C = json.loads(sh(f'cp_get {PD} creators.json')); S = json.loads(sh(f'cp_get {PD} creator-store.json'))
    import datetime; tag = datetime.date.today().isoformat()   # backups are named by the day they were taken
    for name, data in (('creators', C), ('creator-store', S)):
        p = out / f'{name}-{tag}-before-weekly-books.json'; p.write_text(json.dumps(data, ensure_ascii=False, indent=4))
    upload('/home1/thrypjmy/site-backups', out / f'creators-{tag}-before-weekly-books.json', out / f'creator-store-{tag}-before-weekly-books.json')
    no = max(v.get('no', 0) for v in C['media'].values())
    for b in wk['books']:
        iid, pdf = b['item'], REPO / b['pdf']
        if iid in S['items']:
            print(iid, 'already in the store, skipped'); continue
        mid = secrets.token_hex(5); assert mid not in C['media']
        dst = out / f'{mid}.pdf'; dst.write_bytes(pdf.read_bytes())
        upload(f'{PD}/creators', dst)
        upload(f'{PD}/store', out / f'item-{iid}.jpg', *[out / f'prev-{iid}-{k}.jpg' for k in range(1, 6)])
        no += 1
        C['media'][mid] = {'id': mid, 'creator': b['creator'], 'name': b['libname'], 'stored': f'{mid}.pdf', 'kind': 'pdf',
                           'tags': 'book, store, weekly release', 'size': dst.stat().st_size, 'added': wk['added'], 'no': no}
        S['items'][iid] = {'id': iid, 'creator': b['creator'], 'type': 'pdf', 'name': b['name'], 'sub': b['sub'], 'price': b['price'],
                           'file': mid, 'url': '', 'btn': '', 'bullets': b['bullets'], 'released': wk['released'], 'on': True,
                           'order': 0, 'cover': f'item-{iid}.jpg', 'cats': b['cats'], 'preview': [f'prev-{iid}-{k}.jpg' for k in range(1, 6)]}
        print(iid, '-> library #%d (%s), store item, hidden until %s' % (no, mid, wk['released']))
    # save both lists, re-checking nothing changed on the server meanwhile
    for name, data in (('creators', C), ('creator-store', S)):
        now = sh(f'cp_get {PD} {name}.json')
        before = json.loads((out / f'{name}-{tag}-before-weekly-books.json').read_text())
        if json.loads(now) != before:
            sys.exit(f'{name}.json changed on the server while uploading; files are up, re-run to add the entries')
        d = out / 'save'; d.mkdir(exist_ok=True); f = d / f'{name}.json'
        f.write_text(json.dumps(data, ensure_ascii=False, indent=4)); upload(PD, f)
        if json.loads(sh(f'cp_get {PD} {name}.json')) != data:
            sys.exit(f'{name}.json did not save correctly')
    print('saved creators.json and creator-store.json')


if __name__ == '__main__':
    cmd, wkf, out = sys.argv[1], sys.argv[2], pathlib.Path(sys.argv[3])
    wk = json.loads(open(wkf).read())
    {'prepare': prepare, 'upload': upload_week}[cmd](wk, out)
