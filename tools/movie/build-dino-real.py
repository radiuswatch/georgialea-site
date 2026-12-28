#!/usr/bin/env python3
"""Cut a 5-minute Real-style "Lost Baby Dinosaur" movie (first used for Shopify #1004, 2026-12-28).

    python3 tools/movie/build-dino-real.py NAME "MESSAGE LINE 1|LINE 2|..." "SIGN-OFF"

Run it in a folder holding:
  cut/c01..c54.mp4  the scene clips (silent Kling clips are fine; c11 may be missing when cP.mp4 is the preview scene)
  cut/cP.mp4        the preview scene, used in place of scene 11
  vo/v0..v14.wav    Evie's 15 lines (title, 13 story lines, end message), see the LINES list in the session notes
  pics/s01.jpg, pics/s51.jpg, pics/s54.jpg  backgrounds for the title, message card and credits
Output: movie.mp4 (720x1280, about 5:00, under 64 MB, -16 LUFS).
"""
import os, subprocess, sys
from PIL import Image, ImageFilter, ImageDraw, ImageFont, ImageEnhance

NAME = sys.argv[1]
MSG = sys.argv[2].split('|')
SIGN = sys.argv[3] if len(sys.argv) > 3 else ''
R = '/home/user/georgialea-site/'
MU = R + 'docs/emma-bailey/music/'
THEME = R + 'docs/emma-bailey/theme/theme-version-2.mp3'
F = R + 'docs/listing-videos/fonts/Montserrat-ExtraBold.ttf'
V = "fps=24,scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280,setsar=1,format=yuv420p"
ENC = ["-c:v", "libx264", "-crf", "19", "-preset", "medium", "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-ac", "2"]
os.makedirs('seg', exist_ok=True)


def run(a):
    subprocess.run(["ffmpeg", "-v", "error", "-y"] + a, check=True)


def C(*r):
    return ['cut/cP.mp4' if i == 11 else f'cut/c{i:02d}.mp4' for i in r]


def loop(music):
    """Music beds have 1-2 s of silence at their ends; trim it and crossfade 4 copies so a 40 s section never goes quiet."""
    out = f'music/{music}.wav'
    if not os.path.exists(out):
        os.makedirs('music', exist_ok=True)
        tr = "silenceremove=start_periods=1:start_threshold=-40dB,areverse,silenceremove=start_periods=1:start_threshold=-40dB,areverse"
        fc = f"[0:a]aresample=48000,aformat=channel_layouts=stereo,{tr},asplit=4[a][b][c][d];[a][b]acrossfade=d=1.2[ab];[ab][c]acrossfade=d=1.2[abc];[abc][d]acrossfade=d=1.2[o]"
        run(["-i", MU + music, "-filter_complex", fc, "-map", "[o]", out])
    return out


def section(out, clips, music, lines, musvol=0.24):
    n = len(clips); ins = []; fc = ""
    for i, c in enumerate(clips):
        ins += ["-i", c]; fc += f"[{i}:v]trim=0:5,setpts=PTS-STARTPTS,{V}[v{i}];"
    fc += "".join(f"[v{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=0[v];"
    ins += ["-i", loop(music)]
    fc += f"[{n}:a]aresample=48000,aformat=channel_layouts=stereo,volume={musvol},afade=t=in:d=0.8[m];"
    mix = "[m]"
    for k, (w, t) in enumerate(lines):
        ins += ["-i", w]; ms = int(t * 1000)
        fc += f"[{n+1+k}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={ms}|{ms},volume=1.6[n{k}];"; mix += f"[n{k}]"
    dur = 5 * n
    fc += f"{mix}amix=inputs={1+len(lines)}:duration=first:normalize=0,atrim=0:{dur},afade=t=out:st={dur-0.6}:d=0.6[au]"
    run(ins + ["-filter_complex", fc, "-map", "[v]", "-map", "[au]", "-t", str(dur)] + ENC + [out])


def bg(src):
    im = Image.open(src).convert('RGB'); w, h = im.size; s = max(720 / w, 1280 / h)
    im = im.resize((round(w * s), round(h * s))); W, H = im.size
    im = im.crop(((W - 720) // 2, (H - 1280) // 2, (W - 720) // 2 + 720, (H - 1280) // 2 + 1280))
    return ImageEnhance.Brightness(im.filter(ImageFilter.GaussianBlur(14))).enhance(0.55)


def ctext(d, y, t, size, fill):
    f = ImageFont.truetype(F, size)
    while d.textlength(t, font=f) > 660 and size > 24:
        size -= 2; f = ImageFont.truetype(F, size)
    d.text(((720 - d.textlength(t, font=f)) / 2, y), t, font=f, fill=fill, stroke_width=3, stroke_fill=(30, 20, 10))
    return y + size * 1.25


# title card
im = bg('pics/s01.jpg'); d = ImageDraw.Draw(im)
y = ctext(d, 470, NAME, 96, (255, 210, 80)); y = ctext(d, y + 10, 'and the', 44, (255, 255, 255))
y = ctext(d, y + 10, 'Lost Baby', 72, (255, 255, 255)); ctext(d, y, 'Dinosaur', 72, (255, 255, 255))
im.save('poster.png')
# end message card
im = bg('pics/s51.jpg'); d = ImageDraw.Draw(im)
y = ctext(d, 400, f'A message for {NAME}', 40, (255, 210, 80)) + 50
for i, line in enumerate(MSG):
    t = ('\u201c' if i == 0 else '') + line + ('\u201d' if i == len(MSG) - 1 else '')
    y = ctext(d, y, t, 64, (255, 255, 255))
if SIGN:
    y = ctext(d, y + 30, SIGN, 48, (255, 210, 80))
hf = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 64)
d.text(((720 - d.textlength('\u2665', font=hf)) / 2, y + 40), '\u2665', font=hf, fill=(255, 110, 120)); im.save('endmsg.png')
bg('pics/s54.jpg').save('creditsbg.png')
lines = [(NAME, 64, (255, 210, 80)), ('in', 36, (255, 255, 255)), ('The Lost Baby', 56, (255, 255, 255)), ('Dinosaur', 56, (255, 255, 255)), None,
         ('Starring', 34, (255, 210, 80)), (NAME, 50, (255, 255, 255)), None, ('With', 34, (255, 210, 80)), ('Emma', 46, (255, 255, 255)),
         ('Bailey', 46, (255, 255, 255)), ('and Pip', 46, (255, 255, 255)), None, ('Narrated by', 34, (255, 210, 80)), ('Evie', 46, (255, 255, 255)), None,
         ('Made with love for', 34, (255, 210, 80)), (NAME, 50, (255, 255, 255)), None, None, ('Emma and Bailey', 40, (255, 255, 255)),
         ('doglovers.space', 34, (255, 210, 80))]
H = 1280 + sum((l[1] * 1.35 if l else 70) for l in lines) + 700
im = Image.new('RGBA', (720, int(H)), (0, 0, 0, 0)); d = ImageDraw.Draw(im); y = 1280
for l in lines:
    if l is None: y += 70; continue
    y = ctext(d, y, l[0], l[1], l[2]) + l[1] * 0.1
im.save('roll.png')

# 01 opener: six scenes under the sung theme
ins = []; fc = ""
for i, c in enumerate(C(1, 2, 3, 4, 5, 6)):
    ins += ["-i", c]; fc += f"[{i}:v]trim=0:5,setpts=PTS-STARTPTS,{V}[v{i}];"
fc += "".join(f"[v{i}]" for i in range(6)) + "concat=n=6:v=1:a=0,fade=t=in:d=0.8[v];[6:a]atrim=0:30,asetpts=PTS-STARTPTS,aresample=48000,afade=t=out:st=29.2:d=0.8[au]"
run(ins + ["-i", THEME, "-filter_complex", fc, "-map", "[v]", "-map", "[au]", "-t", "30"] + ENC + ["seg/01.mp4"])
# 02 title card, Evie reads the title
run(["-loop", "1", "-t", "5.5", "-i", "poster.png", "-i", "vo/v0.wav", "-i", MU + "1-berry-woods-theme.mp3", "-filter_complex",
     "[0:v]scale=720:1280,fps=24,setsar=1,format=yuv420p[v];"
     "[1:a]aresample=48000,aformat=channel_layouts=stereo,adelay=300|300,volume=1.6[n];[2:a]aresample=48000,aformat=channel_layouts=stereo,volume=0.22[m];"
     "[n][m]amix=inputs=2:duration=longest:normalize=0,atrim=0:5.5,afade=t=out:st=5:d=0.5[au]",
     "-map", "[v]", "-map", "[au]", "-t", "5.5"] + ENC + ["seg/02.mp4"])
section("seg/03.mp4", C(7, 8, 9, 10, 11, 12, 13), "1-berry-woods-theme.mp3", [("vo/v1.wav", 0.4), ("vo/v2.wav", 15.4)])
section("seg/04.mp4", C(14, 15, 16, 17, 18, 19, 20, 21), "1-berry-woods-theme.mp3", [("vo/v3.wav", 0.4), ("vo/v4.wav", 20.4)])
section("seg/05.mp4", C(22, 23, 24, 25, 26, 27), "6-hero-march.mp3", [("vo/v5.wav", 0.4)])
section("seg/06.mp4", C(28, 29, 30, 31, 32, 33, 34, 35), "6-hero-march.mp3", [("vo/v6.wav", 0.4), ("vo/v7.wav", 15.4), ("vo/v8.wav", 30.4)])
section("seg/07.mp4", C(36, 37, 38, 39, 40, 41, 42), "3-storm-chase.mp3", [("vo/v9.wav", 0.4), ("vo/v10.wav", 20.4)])
section("seg/08.mp4", C(43, 44, 45, 46, 47, 48, 49, 50), "1-berry-woods-theme.mp3", [("vo/v11.wav", 0.4), ("vo/v12.wav", 20.4)])
section("seg/09.mp4", C(51, 52, 53, 54), "2-sleepy-berries.mp3", [("vo/v13.wav", 0.4)])
# 10 end message read by Evie
run(["-loop", "1", "-t", "9", "-i", "endmsg.png", "-i", "vo/v14.wav", "-i", MU + "2-sleepy-berries.mp3", "-filter_complex",
     "[0:v]fps=24,setsar=1,format=yuv420p[v];[1:a]aresample=48000,aformat=channel_layouts=stereo,adelay=800|800,volume=1.6[n];"
     "[2:a]atrim=10:19,asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,volume=0.22,afade=t=in:d=1[m];[n][m]amix=inputs=2:duration=longest:normalize=0,atrim=0:9,afade=t=out:st=8.2:d=0.8[au]",
     "-map", "[v]", "-map", "[au]", "-t", "9"] + ENC + ["seg/10.mp4"])
# 11 credits roll over the theme
RH = Image.open('roll.png').height; D = 15
run(["-loop", "1", "-t", str(D), "-i", "creditsbg.png", "-loop", "1", "-t", str(D), "-i", "roll.png", "-i", THEME, "-filter_complex",
     f"[0:v]setsar=1[b];[1:v]format=rgba[r];[b][r]overlay=x=0:y='-(t/{D})*({RH}-1280)':shortest=1,fps=24,format=yuv420p,fade=t=out:st={D-1}:d=1[v];"
     f"[2:a]atrim=15:30,asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,afade=t=in:d=0.5,afade=t=out:st={D-1.5}:d=1.5[au]",
     "-map", "[v]", "-map", "[au]", "-t", str(D)] + ENC + ["seg/11.mp4"])
open('list.txt', 'w').write("".join(f"file 'seg/{i:02d}.mp4'\n" for i in range(1, 12)))
run(["-f", "concat", "-safe", "0", "-i", "list.txt", "-map_metadata", "-1", "-c:v", "libx264", "-crf", "24", "-maxrate", "1500k", "-bufsize", "3000k", "-preset", "medium",
     "-af", "loudnorm=I=-16:TP=-1.5", "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-movflags", "+faststart", "movie.mp4"])
print(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration,size", "-of", "compact", "movie.mp4"], capture_output=True, text=True).stdout)
