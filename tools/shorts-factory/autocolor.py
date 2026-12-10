# python3 autocolor.py PAGE.png OUTDIR [subject]   (REF=colored.png: take each region's color from a full-color version of
#   the same drawing, so people get natural skin colors; Shorts Factory 2026-12-10)
# python3 autocolor.py PAGE.png OUTDIR [subject] -> OUTDIR/L_base.png, L0..L3.png (page colored in 4 stages, kid-crayon palette)
import os, sys, numpy as np
from PIL import Image
from scipy import ndimage
src, out = sys.argv[1], sys.argv[2]
SUBJ = len(sys.argv) > 3 and sys.argv[3] == 'subject'   # big shapes away from the page edges are the animal/snowman: cream, not grass
g = np.array(Image.open(src).convert('L').resize((1200, 1608)))
ink = g < 140
ink_d = ndimage.binary_dilation(ink, iterations=int(os.environ.get("CLOSE", "1")))
lab, n = ndimage.label(~ink_d)
H, W = lab.shape
sizes = ndimage.sum(np.ones_like(lab), lab, range(1, n + 1))
cy = ndimage.mean(np.indices(lab.shape)[0], lab, range(1, n + 1))
top = set(np.unique(lab[0:4, :])) - {0}
edge = set(np.unique(np.concatenate([lab[-4:, :].ravel(), lab[:, :4].ravel(), lab[:, -4:].ravel()]))) - {0}
CREAM = (255, 244, 225)
SKY, GRASS, DIRT = (173, 216, 240), (150, 205, 120), (236, 207, 150)
PAL = [(255, 179, 71), (244, 128, 128), (167, 139, 250), (125, 200, 230), (250, 220, 90),
       (120, 190, 140), (240, 150, 190), (255, 200, 150)]
col = np.zeros((n + 1, 3), np.uint8) + 255
stage = np.zeros(n + 1, int) - 1
order = np.argsort(-sizes)
rng = np.random.default_rng(7)
REF = os.environ.get('REF')
if REF:
    ref = np.array(Image.open(REF).convert('RGB').resize((W, H)))
    lum = ref.mean(2)
def refcol(i):   # median of the colored version inside this region, ignoring its dark outline pixels
    m = (lab == i) & (lum > 70) if REF else None
    if m is None or m.sum() < 30: return None
    return tuple(int(x) for x in np.median(ref[m], axis=0))
for r in order:
    i = r + 1; s = sizes[r]
    if s < 400: continue                      # tiny gaps stay white
    if i in top and cy[r] < H * 0.5: c, st = SKY, 0
    elif SUBJ and s > W * H * float(os.environ.get("SUBJ_MIN", "0.03")) and i not in edge: c, st = CREAM, 1
    elif s > W * H * 0.03 and cy[r] > H * 0.45: c, st = GRASS, 1
    elif s > W * H * 0.03: c, st = (DIRT if cy[r] > H * 0.3 else GRASS), 1
    elif s > 15000: c, st = PAL[int(rng.integers(len(PAL)))], 2
    else: c, st = PAL[int(rng.integers(len(PAL)))], 3
    if REF: c = refcol(i) or c
    col[i] = c; stage[i] = st
base = np.where(ink[..., None], 0, 255).astype(np.uint8).repeat(3, 2)
Image.fromarray(base).save(f'{out}/L_base.png')
cur = base.copy()
for st in range(4):
    m = np.isin(lab, np.where(stage == st)[0])
    cur[m] = col[lab[m]]
    cur[ink] = 0
    Image.fromarray(cur).save(f'{out}/L{st}.png')
