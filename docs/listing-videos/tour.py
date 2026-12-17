# Listing video tour assembly (runs where ffmpeg + Pillow are, e.g. the media sandbox).
#   python3 tour.py order.json  ->  <slug>-tour-wide.mp4 (1920x1080) and <slug>-tour-phone.mp4 (1080x1920)
# order.json: {"slug": "123-maple-ln", "address": "...", "city": "...", "price": "...", "facts": "4 Beds | 3 Baths | 2,850 Sq Ft",
#              "agent": {"name": "...", "brokerage": "...", "phone": "..."}, "music": "music.mp3",
#              "clips": [["clips/c0.mp4", "Welcome Home"], ...], "sample": true, "watermark": true}
#              "style": "blur" (blurred edges, default) or "full" (fills the phone); "music": "" = no music (silent track)
# watermark (trial codes, Joseph 2026-12-17): "SAMPLE · NOT FOR USE" fades in and out across the whole video, again and again,
# so a free trial can't be used for real.
# Brand rule (Joseph 2026-12-17): output shows App Planet USA only; all file metadata is stripped (no tool/model/encoder tags).
# Member kit (monthly plans, 2026-12-17): with "kit": true, plus optional "headshot" / "logo" image paths, this also makes
#   <slug>-tour-mls.mp4     wide, unbranded (no agent, brokerage, logo or company name) for listing sites
#   <slug>-tour-listed.mp4  phone, about 15 s: JUST LISTED opener, 3 rooms, the agent's branded end card
#   <slug>-tour-open.mp4    phone, OPEN HOUSE ("open_house": "Sat 1-4 PM" in order.json, else "Contact me for showing times")
#   <slug>-tour-sold.mp4    phone, JUST SOLD
#   Each of the three carries its own hanging yard sign (Just Listed gold / Open House green / Sold red, with a rider: "Listed by",
#   the showing time, "Sold by") on the opener and on every room, and uses different rooms (first three / middle three / outside + last two).
# and the main phone + wide tours get the headshot (closing card) and logo (opening and closing cards).
# The QR code is made by qr.py (needs segno, which this sandbox can't install): python3 qr.py order.json
# Upload names in the order folder: tour-phone/wide/mls/listed/open/sold.mp4 and qr.png (the site waits for all of them).
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

O = json.load(open(sys.argv[1])); SLUG = O['slug']; T = 'tmp_' + SLUG; os.makedirs(T, exist_ok=True)
FB = next(p for p in (os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts/Montserrat-ExtraBold.ttf'),
                      '/usr/share/fonts/truetype/higgsfield/Montserrat-ExtraBold.ttf') if os.path.isfile(p))
FR = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
F = lambda f, s: ImageFont.truetype(f, s)
GOLD, NAVY = (226, 184, 92), (16, 28, 52)
CLIP = 4.6          # seconds used from each 5 s clip
XF = 0.5            # crossfade


def run(*a): subprocess.run(a, check=True, capture_output=True)


KIT = bool(O.get('kit'))
HEAD = O.get('headshot') if KIT and O.get('headshot') and os.path.isfile(O['headshot']) else None
LOGO = O.get('logo') if KIT and O.get('logo') and os.path.isfile(O['logo']) else None


def head_img(im, path, size, cx, y):
    """Round headshot with a gold ring; returns the bottom y."""
    src = Image.open(path).convert('RGB'); s = min(src.size)
    src = src.crop(((src.width - s) // 2, max(0, (src.height - s) // 4), (src.width - s) // 2 + s, max(0, (src.height - s) // 4) + s)).resize((size, size), Image.LANCZOS)
    m = Image.new('L', (size, size), 0); ImageDraw.Draw(m).ellipse((0, 0, size - 1, size - 1), fill=255)
    ImageDraw.Draw(im).ellipse((cx - size / 2 - 7, y - 7, cx + size / 2 + 7, y + size + 7), fill=GOLD)
    im.paste(src, (int(cx - size / 2), int(y)), m); return y + size


def logo_img(im, path, maxw, maxh, cx, y):
    """Logo on a small white plate (logos arrive as JPG on white); returns the bottom y."""
    src = Image.open(path).convert('RGBA'); bg = Image.new('RGBA', src.size, (255, 255, 255, 255)); bg.alpha_composite(src); src = bg.convert('RGB')
    sc = min(maxw / src.width, maxh / src.height); src = src.resize((max(1, int(src.width * sc)), max(1, int(src.height * sc))), Image.LANCZOS)
    p = 18; ImageDraw.Draw(im).rounded_rectangle((cx - src.width / 2 - p, y - p, cx + src.width / 2 + p, y + src.height + p), radius=14, fill=(255, 255, 255))
    im.paste(src, (int(cx - src.width / 2), int(y))); return y + src.height + p


def card(w, h, lines, path, bg=NAVY, head=None, logo=None):
    """Full-frame title card: lines = [(text, font, size, color)]; optional round headshot above, logo below."""
    im = Image.new('RGB', (w, h), bg); d = ImageDraw.Draw(im)
    hs = int(min(w, h) * .24); lh = int(min(w, h) * .10)
    total = sum(s * 1.35 for _, _, s, _ in lines) + (hs + 44 if head else 0) + (lh + 70 if logo else 0); y = (h - total) / 2
    if head: y = head_img(im, head, hs, w / 2, y) + 44
    for t, f, s, c in lines:
        ft = F(f, s)
        while d.textlength(t, font=ft) > w * .88: ft = F(f, ft.size - 4)
        d.text(((w - d.textlength(t, font=ft)) / 2, y), t, font=ft, fill=c); y += s * 1.35
    d.rectangle((w / 2 - 90, y + 10, w / 2 + 90, y + 16), fill=GOLD)
    if logo: logo_img(im, logo, min(w, h) * .34, lh, w / 2, y + 60)
    im.save(path)


def label(w, h, text, path, phone=False, kind=None):
    """Transparent overlay with the room name (lower left, or centered under the video on phone)."""
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    ft = F(FB, 58 if phone else 50); tw = d.textlength(text, font=ft)
    if phone: x, y = (w - tw) / 2, 1430
    else: x, y = 70, h - 150
    if text.strip():   # no room name given: no room tab
        d.rounded_rectangle((x - 30, y - 18, x + tw + 30, y + 78), radius=14, fill=(16, 28, 52, 200))
        d.rectangle((x - 30, y + 74, x + tw + 30, y + 80), fill=GOLD + (255,))
        d.text((x, y), text, font=ft, fill=(255, 255, 255, 255))
    if phone:   # address band on top, on a dark strip so it reads over the blurred background
        d.rectangle((0, 270, w, 450), fill=(16, 28, 52, 215)); d.rectangle((0, 450, w, 456), fill=GOLD + (255,))
        f2 = F(FB, 54); a = O['address']; aw = d.textlength(a, font=f2)
        d.text(((w - aw) / 2, 300), a, font=f2, fill=(255, 255, 255, 255))
        f3 = F(FR, 44); b = f"{O['price']}  |  {O['facts']}"; bw = d.textlength(b, font=f3)
        d.text(((w - bw) / 2, 380), b, font=f3, fill=GOLD + (255,))
        if kind:   # the stage sign hangs above the address band; Sold drops the price
            if kind == 'sold':
                d.rectangle((0, 370, w, 449), fill=(16, 28, 52, 215)); b = O['facts']; bw = d.textlength(b, font=f3)
                d.text(((w - bw) / 2, 380), b, font=f3, fill=GOLD + (255,))
            sign(im, kind, w / 2, 24, 560)
    im.save(path)


def watermark(w, h, path):
    """Transparent full-frame overlay: a solid band across the middle plus repeated diagonal text."""
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    big = F(FB, 120 if not phone_like(w, h) else 110); txt = 'SAMPLE \u00b7 NOT FOR USE'
    t = Image.new('RGBA', (w * 2, h * 2), (0, 0, 0, 0)); td = ImageDraw.Draw(t); sm = F(FB, 64); step = int(sm.size * 3.2)
    for row, y in enumerate(range(0, h * 2, step)):
        td.text(((row % 2) * 260 - 200, y), ('   ' + txt) * 8, font=sm, fill=(255, 255, 255, 70))
    t = t.rotate(30, resample=Image.BICUBIC); im.alpha_composite(t.crop((w // 2, h // 2, w // 2 + w, h // 2 + h)))
    tw = d.textlength(txt, font=big)
    while tw > w * .9: big = F(FB, big.size - 6); tw = d.textlength(txt, font=big)
    y = h / 2 - big.size * .75
    d.rectangle((0, y - 30, w, y + big.size * 1.5 + 30), fill=(16, 28, 52, 170))
    d.text(((w - tw) / 2, y), txt, font=big, fill=(255, 255, 255, 235))
    im.save(path)


def phone_like(w, h): return h > w


# Joseph 2026-12-17: "Each stage should have a sign that shows what it's for" - a yard sign stays on screen through the whole clip.
SIGN = {'listed': ('JUST LISTED', GOLD, NAVY), 'open': ('OPEN HOUSE', (28, 112, 72), (255, 255, 255)), 'sold': ('SOLD', (180, 28, 38), (255, 255, 255))}


def sign(im, kind, cx, y, sw=620):
    """Hanging real-estate yard sign: arm, two chains, the coloured panel and a white rider (agent / showing time)."""
    d = ImageDraw.Draw(im); k = sw / 620; txt, bg, fg = SIGN[kind]; a = O['agent']['name']
    rider = {'listed': 'Listed by ' + a, 'open': O.get('open_house') or 'Call for showing times', 'sold': 'Sold by ' + a}[kind]
    cream, ink = (246, 241, 230, 255), (16, 28, 52, 255)
    x0, x1 = cx - sw / 2, cx + sw / 2
    d.rounded_rectangle((x0 - 40 * k, y, x1 + 40 * k, y + 14 * k), radius=int(6 * k), fill=cream)          # arm
    for xx in (x0 + 70 * k, x1 - 70 * k):                                                                   # chains
        for i in range(3): d.ellipse((xx - 5 * k, y + (16 + i * 7) * k, xx + 5 * k, y + (24 + i * 7) * k), outline=cream, width=max(2, int(3 * k)))
    py = y + 38 * k; ph = 132 * k
    d.rounded_rectangle((x0, py, x1, py + ph), radius=int(12 * k), fill=cream)
    d.rounded_rectangle((x0 + 8 * k, py + 8 * k, x1 - 8 * k, py + ph - 8 * k), radius=int(8 * k), fill=bg + (255,))
    ft = F(FB, int(84 * k))
    while d.textlength(txt, font=ft) > sw * .86: ft = F(FB, ft.size - 4)
    d.text((cx - d.textlength(txt, font=ft) / 2, py + (ph - ft.size * 1.2) / 2), txt, font=ft, fill=fg + (255,))
    ry = py + ph + 8 * k; rh = 58 * k
    for xx in (x0 + 70 * k, x1 - 70 * k): d.line((xx, py + ph, xx, ry), fill=cream, width=max(2, int(3 * k)))
    fr = F(FB, int(34 * k))
    while d.textlength(rider, font=fr) > sw * .8: fr = F(FB, fr.size - 2)
    rw = max(d.textlength(rider, font=fr) + 60 * k, sw * .6)
    d.rounded_rectangle((cx - rw / 2, ry, cx + rw / 2, ry + rh), radius=int(8 * k), fill=cream)
    d.text((cx - d.textlength(rider, font=fr) / 2, ry + (rh - fr.size * 1.2) / 2), rider, font=fr, fill=ink)
    return ry + rh


SOCIAL = {'listed': ('JUST LISTED', None), 'open': ('OPEN HOUSE', 'open_house'), 'sold': ('JUST SOLD', None)}


def build(w, h, phone, variant='main'):
    """variant: 'main' (phone / wide tour), 'mls' (wide, unbranded) or a SOCIAL key (phone, about 15 s)."""
    tag = variant if variant != 'main' else ('phone' if phone else 'wide'); parts = []
    mls, soc = variant == 'mls', SOCIAL.get(variant)
    W, G, L = (255, 255, 255), (220, 226, 240), (140, 150, 175)
    if soc:
        extra = [(O.get('open_house') or 'Contact me for showing times', FB, 54, W)] if variant == 'open' else []
        lines_in = [(soc[0], FB, 120, GOLD)] + extra + [(O['address'], FB, 86, W), (O['city'], FR, 48, G)] + \
                   ([(O['facts'], FR, 44, W)] if variant == 'sold' else [(O['price'], FB, 72, GOLD), (O['facts'], FR, 44, W)])
    else:
        lines_in = [(('SAMPLE TOUR' if O.get('sample') else 'NOW SHOWING'), FB, 40 if not phone else 52, GOLD),
                    (O['address'], FB, 86 if not phone else 92, W), (O['city'], FR, 48, G),
                    (O['price'], FB, 72, GOLD), (O['facts'], FR, 44, W)]
    card(w, h, lines_in, f'{T}/in-{tag}.png', logo=None if mls else LOGO)
    if soc:   # the big sign on the opening card too
        im = Image.open(f'{T}/in-{tag}.png').convert('RGBA'); sign(im, variant, w / 2, 150, 760); im.convert('RGB').save(f'{T}/in-{tag}.png')
    a = O['agent']
    if mls:   # MLS rules: no agent, brokerage, logo or company name
        card(w, h, [('Thank you for watching', FR, 46, G), (O['address'], FB, 80, W), (O['city'], FR, 48, G),
                    ('Motion is computer-generated from listing photos', FR, 26, L)], f'{T}/out-{tag}.png')
    else:
        card(w, h, [('Schedule a private showing', FR, 46, G), (a['name'], FB, 84, W),
                    (a['brokerage'], FR, 50, G), (a['phone'], FB, 72, GOLD),   # agent's phone stays on the videos (Joseph 2026-12-17); only the buyers' page uses a form
                    ('Video tour by App Planet USA', FR, 32, (170, 180, 205)),
                    ('Motion is computer-generated from listing photos', FR, 26, L)], f'{T}/out-{tag}.png', head=HEAD, logo=LOGO)
    clips = list(enumerate(O['clips']))
    if soc:   # three different rooms per stage so the clips don't look alike
        n = len(clips); pick = {'listed': [0, 1, 2], 'open': [n // 2 - 1, n // 2, n // 2 + 1], 'sold': [0, n - 2, n - 1]}[variant]
        clips = [clips[i] for i in sorted({min(max(i, 0), n - 1) for i in pick})]
    for k, (src, room) in clips:
        label(w, h, room, f'{T}/lab{k}-{tag}.png', phone, variant if soc else None)
        out = f'{T}/s{k}-{tag}.mp4'
        if phone and O.get('style') == 'full':   # full screen: fill the phone, sides of the room cropped
            vf = (f"[0:v]trim=0:{CLIP},setpts=PTS-STARTPTS,scale=-2:1920,crop=1080:1920,fps=30[v];[v][1:v]overlay=0:0,format=yuv420p")
        elif phone:   # blurred fill behind the wide clip, room label + address band over it
            vf = (f"[0:v]trim=0:{CLIP},setpts=PTS-STARTPTS,scale=1080:-2,split[a][b];"
                  f"[a]scale=-2:1920,crop=1080:1920,boxblur=30:3,eq=brightness=-0.15[bg];"
                  f"[bg][b]overlay=0:(H-h)/2[v];[v][1:v]overlay=0:0,fps=30,format=yuv420p")
        else:
            vf = f"[0:v]trim=0:{CLIP},setpts=PTS-STARTPTS,scale={w}:{h},fps=30[v];[v][1:v]overlay=0:0,format=yuv420p"
        run('ffmpeg', '-y', '-v', 'error', '-i', src, '-i', f'{T}/lab{k}-{tag}.png', '-filter_complex', vf, '-an',
            '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', out)
        parts.append(out)
    DIN = 3.0 if soc else 3.5
    for nm, dur in (('in', DIN), ('out', 4.5)):
        run('ffmpeg', '-y', '-v', 'error', '-loop', '1', '-t', str(dur), '-i', f'{T}/{nm}-{tag}.png', '-vf', 'fps=30,format=yuv420p',
            '-c:v', 'libx264', '-crf', '18', f'{T}/{nm}-{tag}.mp4')
    seq = [f'{T}/in-{tag}.mp4'] + parts + [f'{T}/out-{tag}.mp4']
    durs = [DIN] + [CLIP] * len(parts) + [4.5]
    # crossfade chain
    fc, prev, off = [], '0:v', 0
    for i in range(1, len(seq)):
        off += durs[i - 1] - XF; nxt = f'x{i}'
        fc.append(f'[{prev}][{i}:v]xfade=transition=fade:duration={XF}:offset={off:.2f}[{nxt}]'); prev = nxt
    total = sum(durs) - XF * (len(seq) - 1)
    args = ['ffmpeg', '-y', '-v', 'error']
    for s in seq: args += ['-i', s]
    vout = prev
    if O.get('watermark'):   # trial: SAMPLE · NOT FOR USE over every frame
        # Joseph 2026-12-17: "Make the watermark fade in and out not stay on screen". A 6 s cycle (with alpha) that repeats; first version was
        # Then "Make it 3 seconds": on screen 3 s each time (fade in 0.5 s, full 2 s, fade out 0.5 s), hidden 3 s, repeat.
        watermark(w, h, f'{T}/wm-{tag}.png')
        run('ffmpeg', '-y', '-v', 'error', '-loop', '1', '-t', '6', '-i', f'{T}/wm-{tag}.png', '-vf',
            'fps=30,format=rgba,fade=t=in:st=1.5:d=0.5:alpha=1,fade=t=out:st=4:d=0.5:alpha=1', '-c:v', 'png', f'{T}/wm-{tag}.mov')
        fc.append(f'[{prev}][{len(seq) + 1}:v]overlay=0:0:shortest=1,format=yuv420p[wm]'); vout = 'wm'
    # music: our track, the agent's own file, or none (silent track so every player still shows sound controls)
    args += (['-i', O['music']] if O.get('music') else ['-f', 'lavfi', '-t', f'{total + 1:.2f}', '-i', 'anullsrc=r=48000:cl=stereo']) + (['-stream_loop', '-1', '-i', f'{T}/wm-{tag}.mov'] if O.get('watermark') else []) + ['-filter_complex',
             ';'.join(fc) + f';[{len(seq)}:a]atrim=0:{total:.2f},afade=t=in:d=1,afade=t=out:st={total - 2.5:.2f}:d=2.5,loudnorm=I=-16[a]',
             '-map', f'[{vout}]', '-map', '[a]', '-c:v', 'libx264', '-crf', '22', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-level:v', '4.1', '-c:a', 'aac', '-b:a', '160k',
             '-bsf:v', 'filter_units=remove_types=6', '-metadata:s:v', 'encoder=', '-metadata:s:a', 'encoder=',   # no encoder info in the file
             '-map_metadata', '-1', '-fflags', '+bitexact', '-flags:v', '+bitexact', '-flags:a', '+bitexact',
             '-metadata', f"title={O['address']} video tour", '-metadata', 'comment=App Planet USA', '-movflags', '+faststart',
             f'{SLUG}-tour-{tag}.mp4']
    run(*args)
    # The encoder still writes its own tag; a stream-copy pass removes it (checked with ffprobe + strings).
    fin = f'{SLUG}-tour-{tag}.mp4'
    run('ffmpeg', '-y', '-v', 'error', '-i', fin, '-map', '0', '-c', 'copy', '-map_metadata', '-1',
        '-fflags', '+bitexact', '-flags:v', '+bitexact', '-flags:a', '+bitexact',
        '-metadata', f"title={O['address']} video tour", '-metadata', 'comment=App Planet USA',
        '-movflags', '+faststart', f'{T}/clean.mp4')
    os.replace(f'{T}/clean.mp4', fin)
    print(tag, round(total, 1), 's')


build(1920, 1080, False)
build(1080, 1920, True)
if KIT:
    build(1920, 1080, False, 'mls')
    for v in SOCIAL: build(1080, 1920, True, v)
