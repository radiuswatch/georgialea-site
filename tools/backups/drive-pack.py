"""Make the weekly Drive copy from a nightly backup zip: the records only (accounts, credits, orders, posts,
settings), packed into one or more zips under 6 MB each so the Drive connector can upload them.
Each part opens on its own.   python3 -I drive-pack.py <backup.zip> <out folder>   -> one line per part: path sha256"""
import hashlib, io, os, re, sys, zipfile
SKIP = re.compile(r'(\.(mp4|mov|webm|m4a|mp3|wav|png|jpe?g|webp|gif|pdf|zip|tar|gz|epub|ttf|otf|woff2?)$)|\.bak|\.log$', re.I)
LIMIT = 6 * 1024 * 1024
src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
name = os.path.basename(src)[:-4]
z = zipfile.ZipFile(src)
parts, cur, cur_files = [], io.BytesIO(), 0
w = zipfile.ZipFile(cur, 'w', zipfile.ZIP_DEFLATED, compresslevel=9)
def close():
    global w, cur, cur_files
    w.close()
    if cur_files: parts.append(cur.getvalue())
    cur = io.BytesIO(); w = zipfile.ZipFile(cur, 'w', zipfile.ZIP_DEFLATED, compresslevel=9); cur_files = 0
for i in sorted(z.infolist(), key=lambda x: x.filename):
    if i.is_dir() or SKIP.search(i.filename): continue
    data = z.read(i.filename)
    w.writestr(i.filename, data); cur_files += 1
    if cur.tell() > LIMIT - 1024 * 1024: close()   # start a new part before this one nears the limit
close(); w.close()
for n, b in enumerate(parts, 1):
    assert len(b) < 7_000_000, 'part too big'
    p = os.path.join(out, f'{name}-records-part{n}of{len(parts)}.zip')
    open(p, 'wb').write(b); zipfile.ZipFile(p).testzip()
    print(p, hashlib.sha256(b).hexdigest(), len(b))
