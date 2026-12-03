# Cat Lovers birthday ad (60 s, 1080x1920): python3 build.py <work dir>. Same build as the Bailey ad (doglovers/ads/bailey/build.py).
# The work dir holds v1..v10.mp4 (Seedance 5 s shots, jobs.tsv), s10.png, logo.png (catlovers/covers/avatar.jpg),
# vo-main.wav + vo-end.wav (Evie) and music.mp3 (docs/clipper-u/ad1-source/music.mp3). Writes <work dir>/build/cat-birthday-ad.mp4.
import subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
S = sys.argv[1]; B = f"{S}/build"; os.makedirs(B, exist_ok=True); FPS = 30; XF = 0.4; SHOT = 5.0; STEP = SHOT - XF
run = lambda *a: subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', *a], check=True)
F = '/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'; FB = '/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'
enc = ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', '14', '-pix_fmt', 'yuv420p', '-r', str(FPS)]

# ---------- 1. the 10 shots, each 5 s at 1080x1920
from PIL import ImageStat
def band(k):  # some Seedance shots come back with a flat empty band on top: find the first row with picture in it
    top = 0
    for t in (0.3, 2.5, 4.7):
        run('-ss', str(t), '-i', f"{S}/v{k}.mp4", '-frames:v', '1', '-vf', 'scale=1080:1920', f"{B}/probe.png")
        im = Image.open(f"{B}/probe.png").convert('L'); y = 0
        while y < 1900 and ImageStat.Stat(im.crop((0, y, 1080, y + 1))).stddev[0] < 3: y += 1
        top = max(top, y)
    return top + 6 if top else 0
for k in range(1, 11):
    b = band(k); hh = 1920 - b; ww = round(hh * 9 / 16) // 2 * 2; print('shot', k, 'band', b)
    run('-i', f"{S}/v{k}.mp4", '-vf', f'scale=1080:1920,crop={ww}:{hh}:(iw-{ww})/2:{b},scale=1080:1920:flags=lanczos,setsar=1,fps=30',
        '-t', str(SHOT), '-an', *enc, f"{B}/c{k}.mp4")

# ---------- 2. tagline card and end card (stills with a gentle move)
def text_c(d, y, s, font, size, fill, stroke=0, sf=None):
    d.text((540, y), s, font=ImageFont.truetype(font, size), fill=fill, anchor='mm', stroke_width=stroke, stroke_fill=sf)
bg = Image.open(f"{S}/s10.png").convert('RGB'); w, h = bg.size; th = round(w * 16 / 9)
if th <= h: bg = bg.crop((0, (h - th) // 2, w, (h - th) // 2 + th))
bg = bg.resize((1080, 1920), Image.LANCZOS).filter(ImageFilter.GaussianBlur(18))
bg = Image.blend(bg, Image.new('RGB', bg.size, (20, 12, 8)), 0.45); d = ImageDraw.Draw(bg)
text_c(d, 840, 'Your cat.', F, 150, 'white', 6, '#2b1a0e'); text_c(d, 1010, 'Your coloring book.', F, 104, '#FFD23F', 6, '#2b1a0e')
bg.save(f"{B}/tag.png")
ec = Image.new('RGB', (1080, 1920), '#FFF1F8'); d = ImageDraw.Draw(ec)
logo = Image.open(f"{S}/logo.png").convert('RGBA').resize((760, 760), Image.LANCZOS); m = Image.new('L', (760, 760), 0)
ImageDraw.Draw(m).ellipse((8, 8, 752, 752), fill=255); ec.paste(logo, (160, 250), m)
text_c(d, 1130, 'CAT LOVERS', F, 120, '#ff4f9a'); text_c(d, 1235, 'Personalized coloring books', FB, 52, '#5a2a6e')
d.rounded_rectangle((90, 1340, 990, 1520), 40, fill='#FFD23F'); text_c(d, 1430, 'Tap the link in bio', F, 84, '#1a1300')
text_c(d, 1600, 'happycats.website', FB, 58, '#5a2a6e')
text_c(d, 1760, 'Downloadable PDF only. Nothing is printed or shipped.', FB, 32, '#6b6155')
text_c(d, 1810, 'AI-generated ad', FB, 30, '#8a8074')
ec.save(f"{B}/end.png")
def still(img, dur, out, z0, z1):
    n = round(dur * FPS); p = f"(on/{n - 1})"
    run('-loop', '1', '-i', img, '-vf', f"scale=2160:3840,zoompan=z='{z0}+({z1 - z0})*{p}':x='(iw-iw/zoom)/2':y='(ih-ih/zoom)/2':d={n}:s=1080x1920:fps={FPS},format=yuv420p",
        '-frames:v', str(n), *enc, out)
TAG, END = 4.8, 10.0
still(f"{B}/tag.png", TAG, f"{B}/c11.mp4", 1.0, 1.06); still(f"{B}/end.png", END, f"{B}/c12.mp4", 1.04, 1.0)

# ---------- 3. join with dissolves
durs = [SHOT] * 10 + [TAG, END]; inputs = sum((['-i', f"{B}/c{k}.mp4"] for k in range(1, 13)), [])
f, last, t = '', '[0:v]', durs[0]
for k in range(1, 12):
    f += f"{last}[{k}:v]xfade=transition=fade:duration={XF}:offset={t - XF:.3f}[x{k}];"; last = f"[x{k}]"; t += durs[k] - XF
TOTAL = 60.0; tag_at = 10 * STEP; end_at = tag_at + TAG - XF   # 46.0 / 50.4

# ---------- 4. narration: each line starts 0.3 s into its shot; captions follow the spoken phrases
LINES = [  # shot, [(start, end) in vo-main.wav, caption]
 (1, [(0.06, 1.34, "Jayden has a best friend."), (2.03, 2.96, "Her name is Mango.")]),
 (2, [(3.83, 6.16, "So for his birthday,\\NDad grabbed his phone.")]),
 (3, [(6.98, 9.18, "He picked his favorite photos\\Nand sent them in.")]),
 (4, [(10.13, 11.40, "Within 48 hours,"), (11.68, 14.14, "a personalized coloring book\\Nwas ready to download.")]),
 (5, [(15.03, 16.21, "Dad printed it at home.")]),
 (6, [(16.94, 17.91, "Then came the party.")]),
 (7, [(18.74, 19.93, "His name on the cover."), (20.46, 22.02, "Mango on every page.")]),
 (9, [(33.53, 35.29, "Now the whole party\\Ncolors them both.")]),   # redo (Joseph: "the whole party color them both"): vo-main.wav = first take + vo-9b.wav appended at 31.10 s
 (10, [(26.00, 27.88, "Turn your cat\\Ninto a coloring book."), (28.68, 30.80, "Your orders are always\\Nin My orders.")]),
]
GAP = 0.32; pieces, caps = [], []
for shot, ph in LINES:
    at = (shot - 1) * STEP + 0.3
    for a, b, txt in ph:
        a, b = a - 0.05, b + 0.08; pieces.append((a, b, at)); caps.append((at, at + (b - a) + 0.15, txt)); at += (b - a) + GAP
caps.append((end_at + 0.6, end_at + 6.0, "Link in bio.\\Nhappycats.website"))
def ts(x): return f"{int(x // 3600)}:{int(x % 3600 // 60):02d}:{x % 60:05.2f}"
with open(f"{B}/subs.ass", 'w') as fh:
    fh.write("[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 2\n\n[V4+ Styles]\n"
             "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
             "Style: Cap,Inter Display Black,68,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,0,0,0,0,100,100,0,0,1,6,2,2,70,70,430,1\n"
             "Style: Ai,Inter Display Bold,30,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,0,0,0,0,100,100,0,0,1,2,0,9,40,40,60,1\n\n"
             "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n")
    fh.write(f"Dialogue: 0,{ts(0)},{ts(end_at)},Ai,,0,0,0,,AI-generated\n")
    for a, b, txt in caps:
        if txt.startswith('Link'): continue   # the end card already shows it
        fh.write(f"Dialogue: 0,{ts(a)},{ts(b)},Cap,,0,0,0,,{txt}\n")
run(*inputs, '-filter_complex', f + f"{last}subtitles={B}/subs.ass:fontsdir=/usr/share/fonts/opentype/inter[v]", '-map', '[v]', '-t', str(TOTAL), *enc, f"{B}/picture.mp4")

# ---------- 5. sound: looped music bed, Evie's phrases, end line; -16 LUFS
ins = ['-stream_loop', '-1', '-i', f"{S}/music.mp3"]; af = f"[0]atrim=0:{TOTAL},volume=0.22,afade=t=in:d=0.8,afade=t=out:st={TOTAL - 2}:d=2[m];"
for j, (a, b, at) in enumerate(pieces, start=1):
    ins += ['-i', f"{S}/vo-main.wav"]; ms = int(at * 1000)
    af += f"[{j}]atrim={a:.2f}:{b:.2f},asetpts=PTS-STARTPTS,afade=t=in:d=0.03,afade=t=out:st={b - a - 0.05:.2f}:d=0.05,aresample=48000,pan=stereo|c0=c0|c1=c0,adelay={ms}|{ms}[a{j}];"
n = len(pieces) + 1; ins += ['-i', f"{S}/vo-end.wav"]; ms = int((end_at + 0.6) * 1000)
af += f"[{n}]aresample=48000,pan=stereo|c0=c0|c1=c0,adelay={ms}|{ms}[a{n}];"
af += "[m]" + ''.join(f"[a{j}]" for j in range(1, n + 1)) + f"amix=inputs={n + 1}:normalize=0,atrim=0:{TOTAL},loudnorm=I=-16:TP=-1.5:LRA=11[o]"
run(*ins, '-filter_complex', af, '-map', '[o]', '-ar', '48000', '-ac', '2', f"{B}/mix.wav")
run('-i', f"{B}/picture.mp4", '-i', f"{B}/mix.wav", '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'slow', '-crf', '19', '-pix_fmt', 'yuv420p',
    '-profile:v', 'high', '-movflags', '+faststart', '-c:a', 'aac', '-b:a', '160k', '-t', str(TOTAL), f"{B}/cat-birthday-ad.mp4")
print('done', f"{B}/cat-birthday-ad.mp4")
