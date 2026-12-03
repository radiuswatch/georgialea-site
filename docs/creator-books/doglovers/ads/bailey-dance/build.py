#!/usr/bin/env python3
"""Bailey dance ad (Joseph 2026-12-03, "Go 340"): Higgsfield Genjutsu motion copy ("Cat Performer" moves) with Bailey's photo.
v2 (Joseph: "On 3 shot her paws turns to human hands can the scenes for what is being narrated not just random images and use
different music"): only the hop off the couch is kept from the dance clip (her raised paws look like human hands), and every line Evie says plays over the
Bailey-ad shot that shows it. Evie's lines are reused from the Bailey ad (no new voice credits).
Usage: build.py <bailey work dir> <dance.mp4> <music file> <out dir>   (music: docs/creator-books/music/m1-ukulele.mp3)
  -> <out>/bailey-dance-ad.mp4 (1080x1920) and -wide.mp4 (1920x1080)
The Bailey work dir needs vo-main.wav, vo-end.wav and build/c1..c10.mp4 + build/end.png (from ../bailey/build.py)."""
import subprocess, sys
W, DANCE, MUSIC, OUT = sys.argv[1:5]
B = f'{W}/build'
FD = '/home/user/georgialea-site/docs/creator-books/doglovers/personalized'
END = 5.0


def run(*a):
    subprocess.run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-y', *a], check=True)


ENC = ['-an', '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', '-r', '30']
# the dance clip is 4:3 landscape: full picture in the middle, blurred copy filling the 9:16 frame
DV = ('[0]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=28:3,eq=brightness=-0.08[bg];'
      '[0]scale=1080:-2[fg];[bg][fg]overlay=0:(H-h)/2,fps=30,setsar=1{slow}[v]')

# (source, start, length, speed) — dance moments checked frame by frame; the rest of the dance clip is left out
SEQ = [('dance', 14.2, 1.3, 1.3),    # hops off the couch and shakes, all four paws down (slowed to 1.7 s) — the hook
       ('c2', 0.3, 2.6, 1.0),        # Mom on her phone, Bailey's head on her knee (no hand on her) "Bailey isn't just a dog."
       ('c8', 1.0, 2.6, 1.0),        # hug, Bailey jumps up to join    "She's family."
       ('c7', 0.2, 2.8, 1.0),        # Lily's book, Bailey on the cover "Bailey on every page."
       ('c9', 0.5, 2.8, 1.0),        # coloring the page of her and Bailey "Turn your dog into a coloring book."
       ('c10', 1.0, 2.2, 1.0)]       # finished page, Bailey licks her cheek
# Joseph: "On 3 shot her paws turns to human hands" / "Those shots show human hands on the dog": every dance moment where
# her front paws are up looks like human hands, so only the hop (14.2-15.5 s, paws on the floor) is used.
# "Ok no human hands please": no shot where a person's hand touches Bailey (the couch shot c1 is out).
parts, t, starts = [], 0.0, []
for i, (src, ss, ln, sp) in enumerate(SEQ):
    p = f'{OUT}/p{i}.mp4'; starts.append(t)
    if src == 'dance':
        slow = f',setpts={sp}*PTS' if sp != 1 else ''
        run('-ss', str(ss), '-t', str(ln), '-i', DANCE, '-filter_complex', DV.format(slow=slow), '-map', '[v]', *ENC, p)
        t += ln * sp
    else:
        run('-ss', str(ss), '-t', str(ln), '-i', f'{B}/{src}.mp4', '-vf', 'setsar=1,fps=30', *ENC, p)
        t += ln
    parts.append(p)
run('-i', f'{B}/end.png', '-vf', "scale=1080:1920,zoompan=z='1.0+0.0008*on':d=150:s=1080x1920:fps=30,format=yuv420p",
    '-frames:v', str(int(END * 30)), *ENC, f'{OUT}/pend.mp4')
parts.append(f'{OUT}/pend.mp4'); end_at = t; TOTAL = t + END
open(f'{OUT}/list.txt', 'w').write(''.join(f"file '{p}'\n" for p in parts))
run('-f', 'concat', '-safe', '0', '-i', f'{OUT}/list.txt', '-c', 'copy', f'{OUT}/cut.mp4')

# captions: hook over the opening dance, Evie's lines over the matching shots, AI label until the end card
PH = [(0.49, 1.91, "Bailey isn't just a dog.", 1), (2.79, 3.60, "She's family.", 2), (23.58, 24.97, "Bailey on every page.", 3),
      (28.10, 29.92, "Turn your dog\\Ninto a coloring book.", 4)]
def ts(x): return f'{int(x // 3600)}:{int(x % 3600 // 60):02d}:{x % 60:05.2f}'
ass = ['[Script Info]', 'PlayResX: 1080', 'PlayResY: 1920', '', '[V4+ Styles]',
       'Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV',
       'Style: Cap,Lilita One,72,&H00FFFFFF,&H00000000,&H64000000,0,1,6,2,2,60,60,330',
       'Style: Hook,Lilita One,74,&H0000D2FF,&H00000000,&H64000000,0,1,6,2,8,60,60,190',
       'Style: Ai,Lilita One,30,&H00FFFFFF,&H00000000,&H64000000,0,1,2,0,9,40,40,40', '', '[Events]',
       'Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text',
       f"Dialogue: 0,{ts(0)},{ts(starts[2])},Hook,,0,0,0,,When Bailey finds out\\Nshe's in her own coloring book",
       f'Dialogue: 0,{ts(0)},{ts(end_at)},Ai,,0,0,0,,AI-generated']
slots = []
for a, b, txt, k in PH:
    at = starts[k] + 0.25; slots.append(at)
    ass.append(f'Dialogue: 0,{ts(at)},{ts(min(starts[k + 1], at + (b - a) + 0.6))},Cap,,0,0,0,,{txt}')
open(f'{OUT}/subs.ass', 'w').write('\n'.join(ass) + '\n')
run('-i', f'{OUT}/cut.mp4', '-vf', f'subtitles={OUT}/subs.ass:fontsdir={FD}', '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p',
    f'{OUT}/pic.mp4')

# sound: new music bed + Evie phrases + end line, -16 LUFS
ins = ['-stream_loop', '-1', '-i', MUSIC]
af = f"[0]atrim=0:{TOTAL},volume=0.30,afade=t=in:d=0.3,afade=t=out:st={TOTAL - 1.5}:d=1.5[m];"
mix = '[m]'
for i, ((a, b, _, _), at) in enumerate(zip(PH, slots), 1):
    ins += ['-i', f'{W}/vo-main.wav']
    af += f"[{i}]atrim={a - 0.05}:{b + 0.08},asetpts=PTS-STARTPTS,adelay={int(at * 1000)}:all=1[v{i}];"; mix += f'[v{i}]'
n = len(PH) + 1; ins += ['-i', f'{W}/vo-end.wav']
af += f"[{n}]adelay={int((end_at + 0.5) * 1000)}:all=1[ve];"; mix += '[ve]'
af += f"{mix}amix=inputs={n + 1}:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=11[a]"
run(*ins, '-filter_complex', af, '-map', '[a]', '-t', str(TOTAL), '-ar', '48000', f'{OUT}/mix.wav')
run('-i', f'{OUT}/pic.mp4', '-i', f'{OUT}/mix.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k',
    '-shortest', '-movflags', '+faststart', f'{OUT}/bailey-dance-ad.mp4')
# wide copy for the store (blurred sides)
run('-i', f'{OUT}/bailey-dance-ad.mp4', '-filter_complex',
    '[0]scale=1920:-2,crop=1920:1080,boxblur=30:3[bg];[0]scale=-2:1080[fg];[bg][fg]overlay=(W-w)/2:0,format=yuv420p[v]',
    '-map', '[v]', '-map', '0:a', '-c:v', 'libx264', '-crf', '20', '-c:a', 'copy', '-movflags', '+faststart', f'{OUT}/bailey-dance-ad-wide.mp4')
print(f'{OUT}/bailey-dance-ad.mp4  {TOTAL:.1f} s (shots start at {", ".join(f"{s:.1f}" for s in starts)}, end card {end_at:.1f})')
