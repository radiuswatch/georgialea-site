# Member kit QR code (2026-12-17): a print-ready PNG for flyers, yard signs and open houses.
#   python3 qr.py order.json  ->  <slug>-qr.png (1200x1500): the QR code (opens the public tour page, "tour_url"),
#   "Scan to watch the video tour" and the address. Needs Pillow and segno (pip install segno). Upload as qr.png.
import json, sys
import segno
from PIL import Image, ImageDraw, ImageFont

O = json.load(open(sys.argv[1])); NAVY, GOLD = (16, 28, 52), (196, 160, 90)
FONTS = ['/usr/share/fonts/truetype/higgsfield/Montserrat-ExtraBold.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
         '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf']


def font(s):
    for f in FONTS:
        try: return ImageFont.truetype(f, s)
        except OSError: pass
    return ImageFont.load_default()


q = segno.make(O['tour_url'], error='q'); W, H = 1200, 1500
m = q.matrix; n = len(m); box = 1000 // (n + 8); size = box * (n + 8)
im = Image.new('RGB', (W, H), 'white'); d = ImageDraw.Draw(im); x0 = (W - size) // 2 + 4 * box; y0 = 90 + 4 * box
for r, row in enumerate(m):
    for c, v in enumerate(row):
        if v: d.rectangle((x0 + c * box, y0 + r * box, x0 + (c + 1) * box - 1, y0 + (r + 1) * box - 1), fill=NAVY)
y = 90 + size + 30
for t, s, col in (('SCAN TO WATCH THE VIDEO TOUR', 54, GOLD), (O['address'], 64, NAVY), (O.get('city', ''), 44, (90, 100, 120))):
    f = font(s)
    while d.textlength(t, font=f) > W * .9: f = font(f.size - 4)
    d.text(((W - d.textlength(t, font=f)) / 2, y), t, font=f, fill=col); y += s * 1.45
im.save(f"{O['slug']}-qr.png", optimize=True)
print('qr', O['slug'])
