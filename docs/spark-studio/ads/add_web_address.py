"""Put the web address under the "Try it free" button on ad pictures and videos.

Joseph, 2026-12-26: "We need to add the web address under the try free button so it's very visible like on YouTube shorts
there is nothing showing how to get to the studio" and "The website should go out on every ad going forward".

  python3 add_web_address.py PACK_DIR OUT_DIR

Pictures (tall-NN.jpg, square-NN.jpg): the button is found by its green shape; where it is an outline or purple button the
finder misses, the box comes from BUTTONS below (measured by eye). Videos (video-NN.mp4, a slow zoom of tall-NN): the button
is found in the first and last frame and the address follows it in a straight line.
The address sits on a white pill with dark letters, so it reads on light and dark backgrounds alike.
"""
import sys, os, glob, subprocess, tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

URL = 'sparkstudiosai.com'
FONT = '/usr/share/fonts/opentype/inter/Inter-Bold.otf'
# x, y, w, h of the button on pictures the finder can't read (outline or purple buttons), in the picture's own pixels
BUTTONS = {'tall-06': (48, 384, 184, 52), 'tall-07': (48, 568, 176, 56), 'square-05': (51, 573, 282, 85),
           'square-07': (56, 753, 254, 71), 'square-08': (33, 643, 300, 84), 'square-10': (97, 533, 269, 89)}


def find_button(a):
    """The biggest filled green pill (white letters closed up), as x, y, w, h; None if there isn't one."""
    a = a.astype(int); r, g, b = a[..., 0], a[..., 1], a[..., 2]
    m = ndimage.binary_closing((g > 120) & (g - r > 50) & (g - b > 30), iterations=max(3, a.shape[1] // 100))
    lab, _ = ndimage.label(m); best = None
    for i, sl in enumerate(ndimage.find_objects(lab), 1):
        h = sl[0].stop - sl[0].start; w = sl[1].stop - sl[1].start
        if h > a.shape[1] * 0.04 and 2.2 < w / h < 7 and (lab[sl] == i).mean() > 0.8 and (best is None or w * h > best[2] * best[3]):
            best = (sl[1].start, sl[0].start, w, h)
    return best


def pill(width_px, scale):
    """The address on a white pill, about as wide as the button (never narrower than 60% of it)."""
    size = 60
    while True:
        f = ImageFont.truetype(FONT, size); tw = f.getlength(URL)
        if tw <= width_px * 1.15 or size <= 12: break
        size -= 1
    size = max(size, int(14 * scale)); f = ImageFont.truetype(FONT, size); tw = int(f.getlength(URL))
    px, py = size // 2, size // 3
    im = Image.new('RGBA', (tw + 2 * px, size + 2 * py + size // 5), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=im.height // 2, fill=(255, 255, 255, 250), outline=(17, 24, 39, 255), width=max(2, size // 14))
    d.text((px, py - size // 10), URL, font=f, fill=(17, 24, 39, 255))
    return im


def picture(src, dst, name):
    im = Image.open(src).convert('RGB'); box = find_button(np.asarray(im))
    if not box and name in BUTTONS:   # measured on the 1024 (square) or 608 (tall) original: scale to this size
        k = im.width / (1024 if name.startswith('square') else 608); box = tuple(int(v * k) for v in BUTTONS[name])
    if not box: raise SystemExit(f'{name}: no button found and none measured')
    x, y, w, h = box; p = pill(w * 1.7, im.width / 600)
    im.paste(p, (x, y + h + max(6, h // 5)), p); im.save(dst, quality=94)
    return box


def video(src, dst, name):
    tmp = tempfile.mkdtemp(); dur = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', src]))
    boxes = []
    for t in (0.0, max(0.0, dur - 0.1)):
        f = f'{tmp}/f.png'; subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t), '-i', src, '-frames:v', '1', f], check=True)
        boxes.append(find_button(np.asarray(Image.open(f).convert('RGB'))))
    if not all(boxes):   # outline button: frame 0 is the tall picture scaled up; the clip zooms ~7% about the middle
        tb = find_button(np.asarray(Image.open(src.replace('video-', 'tall-')[:-4] + '.jpg').convert('RGB'))) \
            or BUTTONS.get(name.replace('video-', 'tall-'))
        if not tb: raise SystemExit(f'{name}: button not found in the first or last frame')
        k = 1080 / 608; z = 1.07; b0 = tuple(int(v * k) for v in tb)
        boxes = [b0, (int(540 + (b0[0] - 540) * z), int(960 + (b0[1] - 960) * z), int(b0[2] * z), int(b0[3] * z))]
    (x0, y0, w0, h0), (x1, y1, w1, h1) = boxes
    p = pill(max(w0, w1) * 1.7, 1080 / 600); pp = f'{tmp}/pill.png'; p.save(pp)
    gap0, gap1 = y0 + h0 + h0 // 5, y1 + h1 + h1 // 5
    xe = f'{x0}+({x1}-{x0})*t/{dur:.3f}'; ye = f'{gap0}+({gap1}-{gap0})*t/{dur:.3f}'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-loop', '1', '-i', pp, '-filter_complex',
                    f"[0:v][1:v]overlay=x='{xe}':y='{ye}':shortest=1,format=yuv420p[v]", '-map', '[v]', '-map', '0:a?',
                    '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-c:a', 'copy', '-map_metadata', '-1', dst], check=True)
    return boxes


if __name__ == '__main__':
    src_dir, out_dir = sys.argv[1], sys.argv[2]; os.makedirs(out_dir, exist_ok=True)
    for f in sorted(glob.glob(f'{src_dir}/*.jpg')):
        n = os.path.basename(f)[:-4]; print(n, picture(f, f'{out_dir}/{n}.jpg', n))
    for f in sorted(glob.glob(f'{src_dir}/video-*.mp4')):
        n = os.path.basename(f)[:-4]; print(n, video(f, f'{out_dir}/{n}.mp4', n))
