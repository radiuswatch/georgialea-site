# python3 page_short.py LAYERDIR AUDIO.wav OUT.mp4 "Magic Page 2" "The rope bridge" T0,T1,T2,T3 T_turn T_url DUR
# LAYERDIR has L_base.png, L0..L3.png (from autocolor.py). Renders a 1080x1920 "Page of the Day" Short.
import sys, os, subprocess, shutil, tempfile
from PIL import Image, ImageDraw, ImageFont, ImageFilter
LD, AU, OUT, T1, T2 = sys.argv[1:6]
T = [float(x) for x in sys.argv[6].split(',')]; TT, TU, DUR = map(float, sys.argv[7:10])
F = '/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf'
f = lambda n: ImageFont.truetype(F, n)
W, H, FPS = 1080, 1920, 24; G = (46, 125, 50); Y = (253, 216, 53)
PW = 900; PH = int(PW * 1608 / 1200)
L = [Image.open(f'{LD}/L_base.png').convert('RGB')] + [Image.open(f'{LD}/L{i}.png').convert('RGB') for i in range(len(T))]
L = [x.resize((PW, PH), Image.LANCZOS) for x in L]
def page_at(t):
    for i, s in enumerate(T):
        if t < s: return L[i]
        if t < s + 0.7: return Image.blend(L[i], L[i + 1], (t - s) / 0.7)
    return L[-1]
def ctext(d, y, s, font, fill, stroke=0, sf=None):
    w = d.textlength(s, font=font); d.text(((W - w) / 2, y), s, font=font, fill=fill, stroke_width=stroke, stroke_fill=sf)
sh = Image.new('RGBA', (PW + 40, PH + 40), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle([20, 20, PW + 20, PH + 20], 24, fill=(0, 0, 0, 90)); sh = sh.filter(ImageFilter.GaussianBlur(12))
tmp = tempfile.mkdtemp()
for k in range(int(DUR * FPS)):
    t = k / FPS; im = Image.new('RGB', (W, H), G); d = ImageDraw.Draw(im)
    ctext(d, 70, 'PAGE OF THE DAY', f(84), Y); ctext(d, 175, T1, f(56), (255, 255, 255)); ctext(d, 245, T2, f(38), (225, 240, 225))
    x0 = (W - PW) // 2; y0 = 330
    im.paste(sh, (x0 - 20, y0 - 8), sh); d.rounded_rectangle([x0 - 12, y0 - 12, x0 + PW + 12, y0 + PH + 12], 24, fill=(255, 255, 255))
    im.paste(page_at(t), (x0, y0)); yb = y0 + PH + 40
    if t < TT: ctext(d, yb, 'Color along with Emma & Bailey!', f(46), (255, 255, 255))
    elif t < TU:
        s = min(1, (t - TT) / 0.4); ctext(d, yb - 10, 'Your turn! Grab your crayons', f(int(70 * (0.6 + 0.4 * s))), Y, 4, (30, 80, 30))
    else:
        d.rounded_rectangle([170, yb - 10, W - 170, yb + 100], 50, fill=Y); ctext(d, yb + 8, 'doglovers.space', f(68), (30, 80, 30))
    ctext(d, H - 60, 'Emma & Bailey  ·  AI-assisted art', f(28), (200, 230, 200))
    im.save(f'{tmp}/{k:04d}.jpg', quality=90)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '24', '-i', f'{tmp}/%04d.jpg', '-i', AU, '-c:v', 'libx264', '-pix_fmt', 'yuv420p',
                '-crf', '20', '-c:a', 'aac', '-b:a', '160k', '-af', 'apad', '-t', str(DUR), '-movflags', '+faststart', OUT], check=True)
shutil.rmtree(tmp)
