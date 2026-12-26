"""Spark Studios UGC-style ad (Joseph, 2026-12-26: "Remember I still want to use the ad tool that creates all variations";
"All for Spark Studios"). One full-screen tall selfie talking shot (Seedance 2.5, the character's saved voice), big captions
with the spoken word lit up, the "AI-generated spokesperson · #ad" tag, then the Spark end card. Captions, tag and end card
come from news_ad.py so every Spark ad looks the same.

Usage:
  python3 ugc_ad.py --talk TALK.mp4 --words WORDS.json --card END.png --out OUT.mp4 [--join '["ready","-to","-post"]']

TALK.mp4   the tall talking shot (already QA PASS: tools/video-qa/qa.py --talking).
WORDS.json [[start, end, word], ...] word timings of TALK.mp4 (faster-whisper); pieces like "-to" are joined onto the word before.
"""
import argparse, json, os, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from news_ad import W, H, caption_png, tag_png, chunks, run


def main():
    ap = argparse.ArgumentParser()
    for k in ('talk', 'words', 'card', 'out'): ap.add_argument('--' + k, required=True)
    ap.add_argument('--fix', default='{}', help='JSON {misheard: right}')
    ap.add_argument('--hold', type=float, default=3.5)
    a = ap.parse_args()
    fix = json.loads(a.fix); words = []
    for s, e, w in json.load(open(a.words)):
        w = fix.get(w, w)
        if w.startswith('-') and words: words[-1] = [words[-1][0], e, words[-1][2] + w]   # "ready" "-to" "-post" -> "ready-to-post"
        else: words.append([s, e, w])
    talk_len = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', a.talk]))
    tmp = tempfile.mkdtemp()

    tag_png(f'{tmp}/tag.png'); caps = []
    for ci, ch in enumerate(chunks(words, 3)):
        for wi, (s, e, _) in enumerate(ch):
            nxt = ch[wi + 1][0] if wi + 1 < len(ch) else e + 0.25
            pth = f'{tmp}/c{ci}_{wi}.png'; caption_png([w for _, _, w in ch], wi, pth); caps.append((pth, s, nxt))
    caps = [(p, s, min(e, caps[i + 1][1] - 0.034) if i + 1 < len(caps) else e) for i, (p, s, e) in enumerate(caps)]

    # Full-screen selfie video; captions in the lower third, above where TikTok/Reels put their buttons and text.
    inputs = ['-i', a.talk, '-loop', '1', '-i', f'{tmp}/tag.png']
    for p, _, _ in caps: inputs += ['-loop', '1', '-i', p]
    g = [f'[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1,fps=30[s0]', '[s0][1:v]overlay=28:60:shortest=1[s1]']
    last = 's1'
    for k, (_, s, e) in enumerate(caps):
        g.append(f"[{last}][{k + 2}:v]overlay=0:{H - 760}:enable='between(t,{s:.2f},{e:.2f})':shortest=1[s{k + 2}]"); last = f's{k + 2}'
    run('ffmpeg', '-v', 'error', '-y', *inputs, '-filter_complex', ';'.join(g), '-map', f'[{last}]', '-map', '0:a', '-t', str(talk_len),
        '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', f'{tmp}/body.mp4')

    last_word = words[-1][1]; fade_at = min(talk_len, last_word + 0.6)
    run('ffmpeg', '-v', 'error', '-y', '-i', f'{tmp}/body.mp4', '-loop', '1', '-t', str(a.hold + 1), '-i', a.card, '-filter_complex',
        f'[0:v]tpad=stop_mode=clone:stop_duration=2,trim=0:{fade_at + 0.5},setpts=PTS-STARTPTS,fps=30,settb=1/30,format=yuv420p[v0];[1:v]scale={W}:{H},fps=30,settb=1/30,setsar=1,format=yuv420p[v1];'
        f'[v0][v1]xfade=transition=fade:duration=0.5:offset={fade_at:.2f}[v];'
        f'[0:a]atrim=0:{fade_at + 0.5},asetpts=PTS-STARTPTS,afade=t=out:st={fade_at:.2f}:d=0.5,apad=whole_dur={fade_at + a.hold:.2f},loudnorm=I=-16:TP=-1.5:LRA=11[a]',
        '-map', '[v]', '-map', '[a]', '-t', f'{fade_at + a.hold:.2f}', '-map_metadata', '-1', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18',
        '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', a.out)
    print('wrote', a.out)


if __name__ == '__main__':
    main()
