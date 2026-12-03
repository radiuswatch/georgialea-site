#!/usr/bin/env python3
"""Personalized coloring book maker (Joseph 2026-12-03: "What about the automatic feature for the personalized coloring book").
Helper for RUNBOOK.md. Talks to the server only through tools/cpanel/cpanel.sh (text) and upload.mjs (binary).

  pers.py pending                 paid orders that have no finished book yet (JSON lines)
  pers.py fetch OID DIR           DIR/order.json + DIR/photo-N.jpg (from the private .b64 copies the 5-minute sweep writes)
  pers.py pages OID DIR           DIR/page-sources.txt: "<book>:<n> <job id or url>", minus designs this buyer already got;
                                  save each page as DIR/book/<book>_<n>.png
  pers.py build DIR               DIR/<oid>-book.pdf from DIR/cover.pdf, DIR/line-*.png (photo pages) and DIR/book/*.png
  pers.py upload DIR              uploads DIR/<oid>-book.pdf to portal-data/pers; the sweep emails it within ~5 minutes
"""
import base64, json, os, pathlib, subprocess, sys

REPO = pathlib.Path(__file__).resolve().parents[3]
CB = REPO / 'docs/creator-books'
PD = '/home1/thrypjmy/portal-data'


def sh(cmd: str) -> str:
    return subprocess.run(['bash', '-c', f'source {REPO}/tools/cpanel/cpanel.sh >/dev/null 2>&1; {cmd}'],
                          capture_output=True, text=True, check=True).stdout


def orders() -> dict:
    raw = sh(f'cp_get {PD} pers-orders.json 2>/dev/null || true').strip()
    try:
        return json.loads(raw).get('orders', {}) if raw else {}
    except json.JSONDecodeError:
        return {}


def pers_files() -> set:
    out = sh(f'cp_list {PD}/pers 2>/dev/null || true')
    return {ln.split()[-1] for ln in out.splitlines() if ln.strip()}


def ahash(path) -> int:
    """64-bit average hash: near-identical images give near-identical numbers."""
    from PIL import Image
    im = Image.open(path).convert('L').resize((8, 8)); px = list(im.tobytes()); m = sum(px) / 64
    return sum(1 << i for i, v in enumerate(px) if v > m)


def near(a: int, b: int, lim: int = 6) -> bool:
    return bin(a ^ b).count('1') <= lim


def buyer_key(o: dict) -> str:
    import hashlib   # never store the email itself, only a one-way code
    return hashlib.sha256(('pers-v1:' + (o.get('email') or '').strip().lower()).encode()).hexdigest()[:20]


def used_ledger() -> dict:
    raw = sh(f'cp_get {PD} pers-used.json 2>/dev/null || true').strip()
    try:
        return json.loads(raw) if raw.startswith('{') else {}
    except json.JSONDecodeError:
        return {}


def store_items() -> dict:
    d = json.loads(sh(f'cp_get {PD} creator-store.json'))
    return d.get('items', d)


def pending():
    have = pers_files()
    for oid, o in orders().items():
        if o.get('status') == 'paid' and f'{oid}-book.pdf' not in have:
            print(json.dumps({'id': oid, 'creator': o.get('creator'), 'name': o.get('name'), 'book': o.get('book'),
                              'photos': len(o.get('photos', [])), 'paid': o.get('paid')}))


def fetch(oid: str, d: pathlib.Path):
    o = orders().get(oid)
    if not o:
        sys.exit(f'no order {oid}')
    d.mkdir(parents=True, exist_ok=True)
    (d / 'order.json').write_text(json.dumps(o, indent=2))
    for n, ph in enumerate(o.get('photos', []), 1):
        b64 = sh(f'cp_get {PD}/pers {ph}.b64 2>/dev/null || true').strip()
        if not b64:
            sys.exit(f'photo {ph}: no .b64 copy yet (the sweep makes it within 5 minutes of payment); try again later')
        (d / f'photo-{n}.jpg').write_bytes(base64.b64decode(b64))
    keep, seen = [], []
    for f in sorted(d.glob('photo-*.jpg'), key=lambda p: int(p.stem.split('-')[1])):
        h = ahash(f)
        if any(near(h, x, 5) for x in seen):
            f.rename(f.with_suffix('.dup'))   # same shot twice: no credits spent on a twin page
        else:
            seen.append(h); keep.append(f.name)
    print(f'order + {len(keep)} usable photos in {d} ({len(o.get("photos", [])) - len(keep)} near-duplicates skipped)')


def book_id(o: dict) -> str:
    items = store_items()
    for k, it in items.items():
        if it.get('creator') == o['creator'] and it.get('name') == o.get('book') and not it.get('pers'):
            return k
    return 'doglovers1' if o['creator'] == 'doglovers' else 'catlovers1'   # first book if the name is unknown


def tsv(path: pathlib.Path, lo: int, hi: int):
    for ln in path.read_text().splitlines():
        p = ln.split()
        if len(p) >= 2 and p[0].isdigit() and lo <= int(p[0]) < hi:
            yield int(p[0]), p[-1]


def pages(oid: str, d: pathlib.Path):
    o = json.loads((d / 'order.json').read_text()) if (d / 'order.json').exists() else orders()[oid]
    bid = book_id(o)
    cid, num = bid.rstrip('0123456789'), int(bid[len(bid.rstrip('0123456789')):])
    src = {}
    if cid == 'doglovers' and num <= 5:
        for f in ('jobs.tsv', 'ids.tsv'):
            src.update(dict(tsv(CB / 'doglovers' / f, num * 100, num * 100 + 100)))
    elif cid == 'catlovers' and num <= 2:
        src.update(dict(tsv(CB / 'catlovers/ids.tsv', num * 100, num * 100 + 100)))
    else:   # daily books: doglovers{5+N} / catlovers{2+N} -> daily/days/dNN-jobs.tsv rows 1xx (dog) / 2xx (cat)
        n = num - (5 if cid == 'doglovers' else 2)
        f = CB / f'daily/days/d{n:02d}-jobs.tsv'
        if f.exists():
            src.update(dict(tsv(f, 100, 200) if cid == 'doglovers' else tsv(f, 200, 300)))
    if not src:
        sys.exit(f'no page list for {bid}; use the first book of the store instead')
    got = set(used_ledger().get(buyer_key(o), []))
    src = {k: v for k, v in src.items() if f'{bid}:{k}' not in got}
    if len(src) < 40:   # repeat buyer: fill with pages from the store's other books they have not had yet
        others = [f'{cid}{i}' for i in range(1, 6 if cid == 'doglovers' else 3) if f'{cid}{i}' != bid]
        for ob in others:
            n2 = int(ob[len(cid):]); lst = {}
            for f in (('jobs.tsv', 'ids.tsv') if cid == 'doglovers' else ('ids.tsv',)):
                lst.update(dict(tsv(CB / cid / f, n2 * 100, n2 * 100 + 100)))
            for k, v in sorted(lst.items()):
                if len(src) >= 40: break
                if f'{ob}:{k}' not in got: src[f'{ob}:{k}'] = v
    src = {(k if ':' in str(k) else f'{bid}:{k}'): v for k, v in src.items()}
    (d / 'page-sources.txt').write_text(''.join(f'{k} {v}\n' for k, v in sorted(src.items())))   # "<book>:<n> <job id|url>"
    (d / 'book-id.txt').write_text(bid)
    print(f'{bid}: {len(src)} pages listed in page-sources.txt')


def build(d: pathlib.Path):
    from PIL import Image, ImageDraw, ImageFont
    from pypdf import PdfReader, PdfWriter
    o = json.loads((d / 'order.json').read_text()); oid = o['id']
    W, H, M = 1700, 2200, 150                       # letter at 200 dpi, 0.75 in margin
    font = REPO / 'docs/creator-books/doglovers/personalized/LilitaOne-Regular.ttf'
    F = ImageFont.truetype(str(font), 54); f2 = ImageFont.truetype(str(font), 40)

    def page(img_path, caption=''):
        pg = Image.new('RGB', (W, H), 'white'); im = Image.open(img_path).convert('RGB')
        box_h = H - 2 * M - (120 if caption else 0)
        im.thumbnail((W - 2 * M, box_h)); pg.paste(im, ((W - im.width) // 2, M + (box_h - im.height) // 2))
        if caption:
            ImageDraw.Draw(pg).text((W // 2, H - M - 40), caption, font=F, fill=(60, 60, 60), anchor='mm')
        return pg

    name = o.get('name', ''); pet = o.get('pet_name', '')
    who = f'{name} & {pet}' if pet else name
    lines = sorted(d.glob('line-*.png'), key=lambda p: int(p.stem.split('-')[1]))
    book = sorted((d / 'book').glob('*.png'))
    interior, seen, used = [], [], []
    for p in lines:
        h = ahash(p)
        if any(near(h, x) for x in seen): continue
        seen.append(h); interior.append(page(p, who))
    for p in book:
        if len(interior) >= 40:
            break
        h = ahash(p)
        if any(near(h, x) for x in seen): continue   # never the same (or a lookalike) design twice in one book
        seen.append(h); interior.append(page(p)); used.append(p.stem.replace('_', ':'))
    (d / 'used-pages.json').write_text(json.dumps(used))
    end = Image.new('RGB', (W, H), 'white'); dr = ImageDraw.Draw(end)
    dr.text((W // 2, H // 2 - 80), f'Made just for {name}', font=F, fill=(40, 40, 40), anchor='mm')
    if o.get('from'):
        dr.text((W // 2, H // 2 + 10), o['from'], font=f2, fill=(90, 90, 90), anchor='mm')
    dr.text((W // 2, H // 2 + 120), 'Your orders are always in My orders', font=f2, fill=(120, 120, 120), anchor='mm')
    interior.append(end)
    if (d / 'cover.jpg').exists():   # the JPEG cover keeps the file small (the HTML-rendered cover.pdf is ~8 MB)
        interior.insert(0, Image.open(d / 'cover.jpg').convert('RGB').resize((W, H)))
    tmp = d / 'interior.pdf'
    interior[0].save(tmp, save_all=True, append_images=interior[1:], resolution=200, quality=85)
    w = PdfWriter()
    for f in ([] if (d / 'cover.jpg').exists() else [d / 'cover.pdf']) + [tmp]:
        for pg in PdfReader(str(f)).pages:
            w.add_page(pg)
    out = d / f'{oid}-book.pdf'
    with open(out, 'wb') as fh:
        w.write(fh)
    print(f'{out}: {len(w.pages)} pages ({len(interior) - len(used) - 1 - (1 if (d / "cover.jpg").exists() else 0)} photo pages, {len(used)} book pages), '
          f'{out.stat().st_size // 1024} KB')


def upload(d: pathlib.Path):
    o = json.loads((d / 'order.json').read_text()); f = d / f'{o["id"]}-book.pdf'
    env = dict(os.environ, UPDIR=f'{PD}/pers', NODE_USE_ENV_PROXY='1', NODE_EXTRA_CA_CERTS='/root/.ccr/ca-bundle.crt')
    r = subprocess.run(['node', str(REPO / 'tools/cpanel/upload.mjs'), str(f)], env=env, capture_output=True, text=True)
    print(r.stdout.strip().splitlines()[-1] if r.stdout.strip() else r.stderr[-300:])
    if 'uploaded' in r.stdout and (d / 'used-pages.json').exists():
        led = used_ledger(); k = buyer_key(o)
        led[k] = sorted(set(led.get(k, [])) | set(json.loads((d / 'used-pages.json').read_text())))
        tmp = d / 'pers-used.json'; tmp.write_text(json.dumps(led, separators=(',', ':')))
        sh(f'cp_save {PD} pers-used.json {tmp} >/dev/null')
        print(f'recorded {len(led[k])} pages for this buyer in portal-data/pers-used.json')


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    {'pending': lambda: pending(), 'fetch': lambda: fetch(a[1], pathlib.Path(a[2])),
     'pages': lambda: pages(a[1], pathlib.Path(a[2])), 'build': lambda: build(pathlib.Path(a[1])),
     'upload': lambda: upload(pathlib.Path(a[1]))}[a[0]]()
