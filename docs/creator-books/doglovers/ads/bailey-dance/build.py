#!/usr/bin/env python3
"""Bailey dance ad (Joseph 2026-12-03, "Go 340"): Higgsfield Genjutsu motion copy ("Cat Performer" moves) with Bailey's photo.
Reuses Evie's recorded lines from the Bailey ad (no new credits): vo-main.wav phrases + vo-end.wav, music.mp3 and end.png.
Usage: build.py <bailey work dir> <dance.mp4> <out dir>   ->  <out>/bailey-dance-ad.mp4 (1080x1920) and -wide.mp4 (1920x1080)"""
import subprocess, sys
W, DANCE, OUT = sys.argv[1:4]
F = '/home/user/georgialea-site/docs/creator-books/doglovers/personalized/LilitaOne-Regular.ttf'


def run(*a):
    subprocess.run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-y', *a], check=True)


dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', DANCE],
                           capture_output=True, text=True).stdout)
END = 5.0; TOTAL = dur + END
# Evie phrases from vo-main.wav (start, end, caption), placed over the dance
PH = [(0.49, 1.91, "Bailey isn't just a dog."), (2.79, 3.60, "She's family."), (23.58, 24.97, "Bailey on every page."),
      (28.10, 29.92, "Turn your dog\\Ninto a coloring book.")]
slots = [0.6, 2.3, max(4.0, dur * 0.45), max(6.0, dur - 2.6)]

# 1. picture: dance (scaled to 1080x1920) + end card still with a gentle zoom
# the clip comes back 4:3 landscape: full picture in the middle, blurred copy filling the 9:16 frame
run('-i', DANCE, '-filter_complex', '[0]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=28:3,eq=brightness=-0.08[bg];'
    '[0]scale=1080:-2[fg];[bg][fg]overlay=0:(H-h)/2,fps=30,format=yuv420p[v]', '-map', '[v]',
    '-an', '-c:v', 'libx264', '-crf', '18', f'{OUT}/a.mp4')
run('-i', f'{W}/build/end.png', '-vf',
    "scale=1080:1920,zoompan=z='1.0+0.0008*on':d=150:s=1080x1920:fps=30,format=yuv420p", '-frames:v', str(int(END * 30)), '-c:v', 'libx264', '-crf', '18', f'{OUT}/b.mp4')

# 2. captions (ASS): hook at the top, Evie's lines, AI label the whole time
def ts(t): return f'{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}'
ass = ['[Script Info]', 'PlayResX: 1080', 'PlayResY: 1920', '', '[V4+ Styles]',
       'Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV',
       'Style: Cap,Lilita One,72,&H00FFFFFF,&H00000000,&H64000000,0,1,6,2,2,60,60,330',
       'Style: Hook,Lilita One,70,&H0000D2FF,&H00000000,&H64000000,0,1,6,2,8,60,60,170',
       'Style: Ai,Lilita One,30,&H00FFFFFF,&H00000000,&H64000000,0,1,2,0,9,40,40,40', '', '[Events]',
       'Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text',
       f'Dialogue: 0,{ts(0)},{ts(dur)},Hook,,0,0,0,,When she finds out she\'s\\Nin her own coloring book',
       f'Dialogue: 0,{ts(0)},{ts(dur)},Ai,,0,0,0,,AI-generated']
for (a, b, txt), at in zip(PH, slots):
    ass.append(f'Dialogue: 0,{ts(at)},{ts(min(dur, at + (b - a) + 0.4))},Cap,,0,0,0,,{txt}')
open(f'{OUT}/subs.ass', 'w').write('\n'.join(ass) + '\n')
run('-i', f'{OUT}/a.mp4', '-i', f'{OUT}/b.mp4', '-filter_complex',
    f"[0][1]xfade=transition=fade:duration=0.4:offset={dur - 0.4},subtitles={OUT}/subs.ass:fontsdir=/home/user/georgialea-site/docs/creator-books/doglovers/personalized[v]",
    '-map', '[v]', '-t', str(dur - 0.4 + END), '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', f'{OUT}/pic.mp4')
TOTAL = dur - 0.4 + END

# 3. sound: music bed + Evie phrases + end line, -16 LUFS
ins = ['-stream_loop', '-1', '-i', f'{W}/music.mp3']
af = f"[0]atrim=0:{TOTAL},volume=0.30,afade=t=in:d=0.5,afade=t=out:st={TOTAL - 1.5}:d=1.5[m];"
mix = '[m]'
for i, ((a, b, _), at) in enumerate(zip(PH, slots), 1):
    ins += ['-i', f'{W}/vo-main.wav']
    af += f"[{i}]atrim={a - 0.05}:{b + 0.08},asetpts=PTS-STARTPTS,adelay={int(at * 1000)}:all=1[v{i}];"; mix += f'[v{i}]'
n = len(PH) + 1; ins += ['-i', f'{W}/vo-end.wav']
af += f"[{n}]adelay={int((dur - 0.4 + 0.5) * 1000)}:all=1[ve];"; mix += '[ve]'
af += f"{mix}amix=inputs={n + 1}:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=11[a]"
run(*ins, '-filter_complex', af, '-map', '[a]', '-t', str(TOTAL), '-ar', '48000', f'{OUT}/mix.wav')
run('-i', f'{OUT}/pic.mp4', '-i', f'{OUT}/mix.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k',
    '-shortest', '-movflags', '+faststart', f'{OUT}/bailey-dance-ad.mp4')
# 4. wide copy for the store (blurred sides)
run('-i', f'{OUT}/bailey-dance-ad.mp4', '-filter_complex',
    '[0]scale=1920:-2,crop=1920:1080,boxblur=30:3[bg];[0]scale=-2:1080[fg];[bg][fg]overlay=(W-w)/2:0,format=yuv420p[v]',
    '-map', '[v]', '-map', '0:a', '-c:v', 'libx264', '-crf', '20', '-c:a', 'copy', '-movflags', '+faststart', f'{OUT}/bailey-dance-ad-wide.mp4')
print(f'{OUT}/bailey-dance-ad.mp4  {TOTAL:.1f} s')
