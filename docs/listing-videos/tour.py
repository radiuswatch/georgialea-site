# Listing video tour assembly (runs where ffmpeg + Pillow are, e.g. the media sandbox).
#   python3 tour.py order.json  ->  <slug>-tour-wide.mp4 (1920x1080) and <slug>-tour-phone.mp4 (1080x1920)
# order.json: {"slug": "123-maple-ln", "address": "...", "city": "...", "price": "...", "facts": "4 Beds | 3 Baths | 2,850 Sq Ft",
#              "agent": {"name": "...", "brokerage": "...", "phone": "..."}, "music": "music.mp3",
#              "clips": [["clips/c0.mp4", "Welcome Home"], ...], "sample": true, "watermark": true}
# watermark (trial codes, Joseph 2026-12-17): "SAMPLE · NOT FOR USE" fades in and out across the whole video, again and again,
# so a free trial can't be used for real.
# Brand rule (Joseph 2026-12-17): output shows App Planet USA only; all file metadata is stripped (no tool/model/encoder tags).
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

O = json.load(open(sys.argv[1])); SLUG = O['slug']; T = 'tmp_' + SLUG; os.makedirs(T, exist_ok=True)
FB = '/usr/share/fonts/truetype/higgsfield/Montserrat-ExtraBold.ttf'
FR = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
F = lambda f, s: ImageFont.truetype(f, s)
GOLD, NAVY = (226, 184, 92), (16, 28, 52)
CLIP = 4.6          # seconds used from each 5 s clip
XF = 0.5            # crossfade


def run(*a): subprocess.run(a, check=True, capture_output=True)


def card(w, h, lines, path, bg=NAVY):
    """Full-frame title card: lines = [(text, font, size, color)]."""
    im = Image.new('RGB', (w, h), bg); d = ImageDraw.Draw(im)
    total = sum(s * 1.35 for _, _, s, _ in lines); y = (h - total) / 2
    for t, f, s, c in lines:
        ft = F(f, s)
        while d.textlength(t, font=ft) > w * .88: ft = F(f, ft.size - 4)
        d.text(((w - d.textlength(t, font=ft)) / 2, y), t, font=ft, fill=c); y += s * 1.35
    d.rectangle((w / 2 - 90, y + 10, w / 2 + 90, y + 16), fill=GOLD)
    im.save(path)


def label(w, h, text, path, phone=False):
    """Transparent overlay with the room name (lower left, or centered under the video on phone)."""
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    ft = F(FB, 58 if phone else 50); tw = d.textlength(text, font=ft)
    if phone: x, y = (w - tw) / 2, 1430
    else: x, y = 70, h - 150
    d.rounded_rectangle((x - 30, y - 18, x + tw + 30, y + 78), radius=14, fill=(16, 28, 52, 200))
    d.rectangle((x - 30, y + 74, x + tw + 30, y + 80), fill=GOLD + (255,))
    d.text((x, y), text, font=ft, fill=(255, 255, 255, 255))
    if phone:   # address band on top, on a dark strip so it reads over the blurred background
        d.rectangle((0, 270, w, 450), fill=(16, 28, 52, 215)); d.rectangle((0, 450, w, 456), fill=GOLD + (255,))
        f2 = F(FB, 54); a = O['address']; aw = d.textlength(a, font=f2)
        d.text(((w - aw) / 2, 300), a, font=f2, fill=(255, 255, 255, 255))
        f3 = F(FR, 44); b = f"{O['price']}  |  {O['facts']}"; bw = d.textlength(b, font=f3)
        d.text(((w - bw) / 2, 380), b, font=f3, fill=GOLD + (255,))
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


def build(w, h, phone):
    tag = 'phone' if phone else 'wide'; parts = []
    lines_in = [(('SAMPLE TOUR' if O.get('sample') else 'NOW SHOWING'), FB, 40 if not phone else 52, GOLD),
                (O['address'], FB, 86 if not phone else 92, (255, 255, 255)), (O['city'], FR, 48, (220, 226, 240)),
                (O['price'], FB, 72, GOLD), (O['facts'], FR, 44, (255, 255, 255))]
    card(w, h, lines_in, f'{T}/in-{tag}.png')
    a = O['agent']
    card(w, h, [('Schedule a private showing', FR, 46, (220, 226, 240)), (a['name'], FB, 84, (255, 255, 255)),
                (a['brokerage'], FR, 50, (220, 226, 240)), (a['phone'], FB, 72, GOLD),
                ('Video tour by App Planet USA', FR, 32, (170, 180, 205)),
                ('Motion is computer-generated from listing photos', FR, 26, (140, 150, 175))], f'{T}/out-{tag}.png')
    for k, (src, room) in enumerate(O['clips']):
        label(w, h, room, f'{T}/lab{k}-{tag}.png', phone)
        out = f'{T}/s{k}-{tag}.mp4'
        if phone:   # blurred fill behind the wide clip, room label + address band over it
            vf = (f"[0:v]trim=0:{CLIP},setpts=PTS-STARTPTS,scale=1080:-2,split[a][b];"
                  f"[a]scale=-2:1920,crop=1080:1920,boxblur=30:3,eq=brightness=-0.15[bg];"
                  f"[bg][b]overlay=0:(H-h)/2[v];[v][1:v]overlay=0:0,fps=30,format=yuv420p")
        else:
            vf = f"[0:v]trim=0:{CLIP},setpts=PTS-STARTPTS,scale={w}:{h},fps=30[v];[v][1:v]overlay=0:0,format=yuv420p"
        run('ffmpeg', '-y', '-v', 'error', '-i', src, '-i', f'{T}/lab{k}-{tag}.png', '-filter_complex', vf, '-an',
            '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', out)
        parts.append(out)
    for nm, dur in (('in', 3.5), ('out', 4.5)):
        run('ffmpeg', '-y', '-v', 'error', '-loop', '1', '-t', str(dur), '-i', f'{T}/{nm}-{tag}.png', '-vf', 'fps=30,format=yuv420p',
            '-c:v', 'libx264', '-crf', '18', f'{T}/{nm}-{tag}.mp4')
    seq = [f'{T}/in-{tag}.mp4'] + parts + [f'{T}/out-{tag}.mp4']
    durs = [3.5] + [CLIP] * len(parts) + [4.5]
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
    args += ['-i', O['music']] + (['-stream_loop', '-1', '-i', f'{T}/wm-{tag}.mov'] if O.get('watermark') else []) + ['-filter_complex',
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
