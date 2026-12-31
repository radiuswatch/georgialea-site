"""Spark Studios photo ad 2 (six photos, kiss then wave last): old photo -> restored -> smiling and waving (tall 1080x1920).
Usage: python3 build.py SRC OUT   (SRC holds p1-6.jpg originals, r1-6.png restored, v1-6.mp4 moving shots (v4 is the 10 s kiss and wave),
vo.mp3 voice, mu.mp3 music, mark.png watermark). Voice timings are fixed for this narration (see README)."""
import os, sys, subprocess
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, '/home/user/georgialea-site/docs/spark-studio/minidrama')
import endcard as E

SRC, OUT = map(os.path.abspath, sys.argv[1:3]); os.makedirs(OUT, exist_ok=True)
W, H = 1080, 1920
P = lambda *a: os.path.join(SRC, *a); O = lambda *a: os.path.join(OUT, *a)
LABEL = {'old': 'Before', 'fix': 'Restored', 'live': 'Brought to life'}
SUB = {'old': 'The photo as it is today', 'fix': 'Clear and bright, in seconds', 'live': 'Smiling and waving'}

def box_for(n):
    im = Image.open(P(f'r{n}.png')); bw = 1044; bh = int(bw * im.height / im.width)
    if bh > 1180: bh = 1180; bw = int(bh * im.width / im.height)
    bw -= bw % 2; bh -= bh % 2
    return (W - bw) // 2, 470 + (1180 - bh) // 2, bw, bh

def cover(im, bw, bh):
    r = max(bw / im.width, bh / im.height); im = im.resize((int(im.width * r) + 1, int(im.height * r) + 1), Image.LANCZOS)
    x, y = (im.width - bw) // 2, (im.height - bh) // 2
    return im.crop((x, y, x + bw, y + bh))

def frame(kind, n, photo=None):
    img = E.soft_bg(W, H).convert('RGBA'); d = ImageDraw.Draw(img)
    mk = Image.open(P('mark.png')).convert('RGBA'); img.alpha_composite(mk, (40, 40))
    f = E.font(E.F_XB, 112); t = LABEL[kind]; tw = d.textlength(t, font=f)
    E.gradient_text(img, (int((W - tw) / 2), 190), t, f)
    d.text((W // 2, 340), SUB[kind], font=E.font(E.F_SB, 48), fill=(75, 85, 99), anchor='ma')
    x, y, bw, bh = box_for(n)
    E.card(img, (x - 12, y - 12, x + bw + 12, y + bh + 12), 26)
    if photo is not None: img.paste(cover(photo, bw, bh).convert('RGB'), (x, y))
    d.text((W // 2, 1770), 'sparkstudiosai.com', font=E.font(E.F_SB, 44), fill=(75, 85, 99), anchor='ma')
    return img.convert('RGB')

def ff(*a): subprocess.run(['ffmpeg', '-v', 'error', '-y', *a], check=True)
ENC = ['-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-r', '30', '-crf', '18', '-an']

def still(path, dur, out):
    ff('-loop', '1', '-t', f'{dur}', '-i', path, '-vf', 'fps=30,format=yuv420p', *ENC, out)

segs = []
# 1) the faded photos (voice line 1, 0.0-6.2 s)
ORDER = [1]   # the chair photo (kiss, then both wave) is the finale
XF = 0.5   # each half of the dip through the empty background between shots (see the join below)
for n, dur in zip(ORDER, [6.2]):
    # the old photo drifts very slowly inside its frame, so the opening never looks stopped
    frame('old', n).save(O(f'old{n}.png')); x, y, bw, bh = box_for(n)
    cover(Image.open(P(f'p{n}.jpg')), int(bw * 1.06), int(bh * 1.06)).convert('RGB').save(O(f'oldp{n}.png'))
    ff('-loop', '1', '-t', f'{dur}', '-i', O(f'old{n}.png'), '-loop', '1', '-t', f'{dur}', '-i', O(f'oldp{n}.png'), '-filter_complex',
       f"[1]fps=30,crop={bw}:{bh}:x='(iw-ow)*t/{dur}':y='(ih-oh)/2'[p];[0]fps=30[b];[b][p]overlay={x}:{y}:shortest=1,format=yuv420p", *ENC, O(f's_old{n}.mp4'))
    segs.append(O(f's_old{n}.mp4'))
# 2) wipe to the restored photo (line 2, 6.2-12.7 s)
for n, dur in zip(ORDER, [6.4]):
    x, y, bw, bh = box_for(n); cover(Image.open(P(f'r{n}.png')), int(bw * 1.06), int(bh * 1.06)).convert('RGB').save(O(f'fixp{n}.png'))
    frame('fix', n, Image.open(P(f'p{n}.jpg'))).save(O(f'fa{n}.png')); frame('fix', n, Image.open(P(f'r{n}.png'))).save(O(f'fb{n}.png'))
    ff('-loop', '1', '-t', f'{dur}', '-i', O(f'fa{n}.png'), '-loop', '1', '-t', f'{dur}', '-i', O(f'fb{n}.png'), '-loop', '1', '-t', f'{dur}', '-i', O(f'fixp{n}.png'), '-filter_complex',
       f"[0]fps=30,format=yuv420p[a];[2]fps=30,crop={bw}:{bh}:x='(iw-ow)*t/{dur}':y='(ih-oh)/2'[p];[1]fps=30[bg];[bg][p]overlay={x}:{y}:shortest=1,format=yuv420p[b];[a][b]xfade=transition=wipeleft:duration=1.2:offset=0.8,trim=0:{dur}", *ENC, O(f's_fix{n}.mp4'))
    segs.append(O(f's_fix{n}.mp4'))
# 3) the moving shots (line 3 from 12.7 s). The last one is the 10 s kiss on the cheek, then both wave (v4.mp4)
LIVE = [(n, f'v{n}.mp4', 6.2) for n in ORDER]   # full waves (Joseph: "give the time to wave")
for n, src, dur in LIVE:
    frame('live', n).save(O(f'lv{n}.png')); x, y, bw, bh = box_for(n)
    ff('-loop', '1', '-t', f'{dur}', '-i', O(f'lv{n}.png'), '-i', P(src), '-filter_complex',
       f'[1]tpad=stop_mode=clone:stop_duration=1.5,scale={bw}:{bh}:force_original_aspect_ratio=increase:flags=lanczos,crop={bw}:{bh},unsharp=5:5:0.8:5:5:0.0,fps=30[v];[0]fps=30[b];[b][v]overlay={x}:{y}:shortest=1,format=yuv420p', *ENC, O(f's_live{n}.mp4'))
    segs.append(O(f's_live{n}.mp4'))
# 4) end card (4.8 s), the call to action is spoken over it
END_DUR = 5.3
img = E.soft_bg(W, H).convert('RGBA'); d = ImageDraw.Draw(img); f = E.font(E.F_XB, 118); y = 170
for ln in ['Bring your photos', 'back to life']:
    tw = d.textlength(ln, font=f); E.gradient_text(img, (int((W - tw) / 2), y), ln, f); y += 135
d.text((W // 2, y + 25), 'Restore · Animate · Share', font=E.font(E.F_SB, 48), fill=(75, 85, 99), anchor='ma')
pic = Image.open(P('r1.png')).convert('RGB'); pw = 820; ph = int(pw * pic.height / pic.width) // 2 * 2; px, py = (W - pw) // 2, y + 120
E.card(img, (px - 18, py - 18, px + pw + 18, py + ph + 18), 34)
m = Image.new('L', (pw, ph), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, pw, ph), 22, fill=255); img.paste(cover(pic, pw, ph), (px, py), m)
E.bottom(d, W // 2, py + ph + 90, H - 140)
img.convert('RGB').save(O('end.png')); still(O('end.png'), END_DUR, O('s_end.mp4')); segs.append(O('s_end.mp4'))

def dur_of(p): return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout)
# between shots: the picture fades out to the empty background, then the next fades in (never two photos on top of each other;
# Joseph: the double images looked blurry). GAP is the empty background, XF each half of the blend.
gi = E.soft_bg(W, H).convert('RGBA'); gi.alpha_composite(Image.open(P('mark.png')).convert('RGBA'), (40, 40))
ImageDraw.Draw(gi).text((W // 2, 1770), 'sparkstudiosai.com', font=E.font(E.F_SB, 44), fill=(75, 85, 99), anchor='ma')
gi.convert('RGB').save(O('gap.png')); still(O('gap.png'), 2 * XF + 0.15, O('s_gap.mp4'))
main = segs; segs = []; idx = []
for i, p in enumerate(main):
    if i: segs.append(O('s_gap.mp4'))
    idx.append(len(segs)); segs.append(p)
D = [dur_of(p) for p in segs]; allst = [sum(D[:i]) - XF * i for i in range(len(D))]; TOTAL = allst[-1] + D[-1]
starts = [allst[j] for j in idx]
inp = sum((['-i', p] for p in segs), []); fc = ''; last = '[0:v]'
for i in range(1, len(segs)):
    fc += f'{last}[{i}:v]xfade=transition=fade:duration={XF}:offset={allst[i]:.3f}[x{i}];'; last = f'[x{i}]'
ff(*inp, '-filter_complex', fc.rstrip(';'), '-map', last, *ENC, O('video.mp4'))
T_FIX, T_LIVE, END_AT = starts[1], starts[2], starts[-1]
# sound: lines 1-3 from the start, "Create yours today..." moved onto the end card, music under it, social level
cta = int((END_AT + 0.5) * 1000)   # "Create yours today..." starts half a second into the end card
# the 30 s music fades out at its end, so a second pass is blended in over 3 s instead of a plain repeat
ff('-i', O('video.mp4'), '-i', P('vo.mp3'), '-i', P('mu.mp3'), '-i', P('mu.mp3'), '-i', P('mu.mp3'), '-filter_complex',
   f'[1]atrim=0:6.0,asetpts=N/SR/TB,adelay=400|400[a0];[1]atrim=6.2:12.4,asetpts=N/SR/TB,adelay={int((T_FIX+0.4)*1000)}|{int((T_FIX+0.4)*1000)}[ab];'
   f'[1]atrim=12.6:18.6,asetpts=N/SR/TB,adelay={int((T_LIVE+0.4)*1000)}|{int((T_LIVE+0.4)*1000)}[ac];[a0][ab][ac]amix=inputs=3:normalize=0[a1];'
   f'[1]atrim=18.8,asetpts=N/SR/TB,adelay={cta}|{cta}[a2];'
   f'[2]atrim=0:26[m1];[3]atrim=2,asetpts=N/SR/TB[m2];[m1][m2]acrossfade=d=3[mx];[mx][4]acrossfade=d=3[mm];[mm]volume=0.16,afade=t=out:st={TOTAL - 1.7:.2f}:d=1.7[m];[a1][a2][m]amix=inputs=3:duration=longest:normalize=0,'
   f'atrim=0:{TOTAL:.2f},loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000[a]',
   '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', O('photo-ad.mp4'))
print('done', O('photo-ad.mp4'))
