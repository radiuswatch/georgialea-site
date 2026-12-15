# KDP files only (interior.pdf, cover.pdf, listing.txt) for one book of a daily-run day, from W/raw (pages 101-130 + cover 601 for the dog book).
#   python3 kdp_only.py NN dog W     (Joseph 2026-12-15: "get these books ready for kdp")
import sys, os, subprocess
NN, KIND, W = sys.argv[1], sys.argv[2], os.path.abspath(sys.argv[3])
H = os.path.dirname(os.path.abspath(__file__))
sys.argv = ['make.py', NN, 'info']
src = open(f'{H}/make.py').read().split("\nif ACT == 'requests'")[0]
g = {'__file__': f'{H}/make.py', '__name__': 'kdp'}; sys.path.insert(0, H); exec(compile(src, 'make.py', 'exec'), g)
b = [x for x in g['B'] if x['kind'] == KIND][0]
from PIL import Image
os.makedirs(f'{W}/pages', exist_ok=True)
for k in range(1, g['NP'] + 1):
    i = b['n'] * 100 + k; im = g['flat'](f'{W}/raw/{i}.png').convert('L').resize((2235, 2994), Image.LANCZOS)
    im.point(lambda v: 255 if v > 150 else 0).convert('1').save(f'{W}/pages/{i}.png', dpi=(300, 300), optimize=True)
od = f'{W}/out/{b["n"]}-{b["slug"]}'; os.makedirs(od, exist_ok=True)
for name, fn in (('interior', g['interior']), ('digital', g['digital']), ('cover', g['cover'])): open(f'{od}/{name}.html', 'w').write(fn(W, b))
open(f'{od}/front.html', 'w').write(g['head'](8.5, 11) + f'<div class="pg">{g["front_panel"](W, b, 11)}</div></body></html>')
open(f'{od}/listing.txt', 'w').write(g['listing'](b))
subprocess.run(['node', f'{H}/render.cjs', f'{W}/out'], check=True)
print('done', b['title'], 'pages', g['PAGES'], 'spine', g['SPINE'])
