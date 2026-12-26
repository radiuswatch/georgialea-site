"""Spark Studios "news" ad (Joseph, 2026-12-25: "I want to use ads like this with Darius and maya to pump and promote Spark
Studios"). Layout copied from the reference ad he sent: the product on screen in the top part, the spokesperson talking in a
home office below, big captions with the spoken word lit up, an "AI-generated spokesperson · #ad" tag, then the Spark end card
(end-news.html, the same look as the drama/ads end card).

Usage:
  python3 news_ad.py --talk TALK.mp4 --rec SITE.webm --words WORDS.json --plan PLAN.json --card END.png --out OUT.mp4

TALK.mp4   the square talking shot (Seedance 2.5 with the character's saved voice); its sound is the ad's sound.
SITE.webm  a phone screen recording of the live site (390x844), e.g. made with rec.cjs (see README below).
WORDS.json [[start, end, word], ...] from faster-whisper word timings of TALK.mp4 (fix misheard words with --fix).
PLAN.json  [{"at": ad_seconds, "from": rec_seconds, "dur": seconds, "top": css_px_from_top}, ...] which part of the
           recording shows while the person talks; segments run back to back from 0.
"""
import argparse, json, os, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
TOP_H = 1040            # screen recording area
SCALE = 1.95            # recording css px -> ad px (390 css wide -> 760 px)
F_XB = '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'
F_SB = '/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'


def run(*a):
    subprocess.run(a, check=True)


def caption_png(words, lit, path):
    """One caption line: the chunk's words in white, the spoken one in Spark green, heavy outline."""
    f = ImageFont.truetype(F_XB, 74)
    img = Image.new('RGBA', (W, 260), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    gap = 22
    sizes = [d.textlength(w, font=f) for w in words]
    lines, cur, cw = [], [], 0
    for w, s in zip(words, sizes):          # wrap to at most 2 lines of 940 px
        if cur and cw + gap + s > 940: lines.append(cur); cur, cw = [], 0
        cur.append((w, s)); cw += (gap if cw else 0) + s
    lines.append(cur)
    y = 260 - len(lines) * 100 - 20; i = 0
    for ln in lines:
        x = (W - (sum(s for _, s in ln) + gap * (len(ln) - 1))) / 2
        for w, s in ln:
            col = (110, 231, 183) if i == lit else (255, 255, 255)
            d.text((x, y), w, font=f, fill=col, stroke_width=9, stroke_fill=(0, 0, 0))
            x += s + gap; i += 1
        y += 100
    img.save(path)


def tag_png(path):
    f = ImageFont.truetype(F_SB, 30); t = 'AI-generated spokesperson · #ad'
    d0 = ImageDraw.Draw(Image.new('RGBA', (10, 10))); tw = d0.textlength(t, font=f)
    img = Image.new('RGBA', (int(tw) + 44, 56), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    d.rounded_rectangle((0, 0, img.width - 1, 55), 28, fill=(0, 0, 0, 150)); d.text((22, 10), t, font=f, fill=(255, 255, 255))
    img.save(path)


def chunks(words, n=4):
    """Groups of up to n words, broken after sentence ends; each word keeps its own time."""
    out, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) == n or w[2][-1:] in '.,?!': out.append(cur); cur = []
    if cur: out.append(cur)
    return out


def main():
    ap = argparse.ArgumentParser()
    for k in ('talk', 'rec', 'words', 'plan', 'card', 'out'): ap.add_argument('--' + k, required=True)
    ap.add_argument('--fix', default='{}', help='JSON {misheard: right}, e.g. {"GBT.": "GPT."}')
    ap.add_argument('--hold', type=float, default=3.5)
    ap.add_argument('--card-at', type=float, default=None, help='show the end card from this second while the voice goes on: '
                    'for a talking shot whose mouth stops before the words do (Darius plugin ad, 2026-12-26)')
    a = ap.parse_args()
    words = json.load(open(a.words)); fix = json.loads(a.fix); plan = json.load(open(a.plan))
    words = [[s, e, fix.get(w, w)] for s, e, w in words]
    talk_len = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', a.talk]))
    tmp = tempfile.mkdtemp()

    # 1. top: the recording parts, scaled, each with its own window, on a dark backdrop
    rw = int(390 * SCALE); parts = []
    for i, p in enumerate(plan):
        o = f'{tmp}/top{i}.mp4'; y = int(p['top'] * SCALE)
        run('ffmpeg', '-v', 'error', '-y', '-ss', str(p['from']), '-t', str(p['dur']), '-i', a.rec, '-vf',
            f'scale={rw}:-2,crop={rw}:{TOP_H - 80}:0:{y},pad={W}:{TOP_H}:{(W - rw) // 2}:60:0x05070F,fps=30,setsar=1',
            '-an', '-c:v', 'libx264', '-preset', 'fast', '-crf', '16', o)
        parts.append(o)
    lst = f'{tmp}/l.txt'; open(lst, 'w').write(''.join(f"file '{p}'\n" for p in parts))
    run('ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-t', str(talk_len), '-c:v', 'libx264', '-preset', 'fast', '-crf', '16', f'{tmp}/top.mp4')

    # 2. captions + tag pictures
    tag_png(f'{tmp}/tag.png'); caps = []
    for ci, ch in enumerate(chunks(words)):
        for wi, (s, e, _) in enumerate(ch):
            nxt = ch[wi + 1][0] if wi + 1 < len(ch) else e + 0.25
            pth = f'{tmp}/c{ci}_{wi}.png'; caption_png([w for _, _, w in ch], wi, pth); caps.append((pth, s, nxt))
    # never two captions at once: each one ends a frame before the next begins
    caps = [(p, s, min(e, caps[i + 1][1] - 0.034) if i + 1 < len(caps) else e) for i, (p, s, e) in enumerate(caps)]

    # 3. stack: top recording, talking shot (scaled to 1080, the face kept), captions, tag; then the end card
    inputs = ['-i', f'{tmp}/top.mp4', '-i', a.talk, '-loop', '1', '-i', f'{tmp}/tag.png']
    for p, _, _ in caps: inputs += ['-loop', '1', '-i', p]
    bot_h = H - TOP_H
    g = [f'[1:v]scale={W}:{W},crop={W}:{bot_h}:0:40,setsar=1[b]', f'[0:v][b]vstack[s0]', f'[s0][2:v]overlay=28:28:shortest=1[s1]']
    last = 's1'
    for k, (_, s, e) in enumerate(caps):
        g.append(f"[{last}][{k + 3}:v]overlay=0:{H - 420}:enable='between(t,{s:.2f},{e:.2f})':shortest=1[s{k + 2}]"); last = f's{k + 2}'
    run('ffmpeg', '-v', 'error', '-y', *inputs, '-filter_complex', ';'.join(g), '-map', f'[{last}]', '-map', '1:a', '-t', str(talk_len),
        '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', f'{tmp}/body.mp4')

    # 4. end card: fade in after the last word, hold, voice-free tail; strip all file labels
    last_word = words[-1][1]; fade_at = min(talk_len, last_word + 0.6)
    vf = a.card_at if a.card_at is not None else fade_at; total = max(vf + a.hold, fade_at + 1.2)
    run('ffmpeg', '-v', 'error', '-y', '-i', f'{tmp}/body.mp4', '-loop', '1', '-t', str(total - vf + 1), '-i', a.card, '-filter_complex',
        f'[0:v]tpad=stop_mode=clone:stop_duration=2,trim=0:{vf + 0.5},setpts=PTS-STARTPTS,fps=30,settb=1/30,format=yuv420p[v0];[1:v]scale={W}:{H},fps=30,settb=1/30,setsar=1,format=yuv420p[v1];'
        f'[v0][v1]xfade=transition=fade:duration=0.5:offset={vf:.2f}[v];'
        f'[0:a]atrim=0:{fade_at + 0.5},asetpts=PTS-STARTPTS,afade=t=out:st={fade_at:.2f}:d=0.5,apad=whole_dur={total:.2f},loudnorm=I=-16:TP=-1.5:LRA=11[a]',
        '-map', '[v]', '-map', '[a]', '-t', f'{total:.2f}', '-map_metadata', '-1', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18',
        '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', a.out)
    print('wrote', a.out)


if __name__ == '__main__':
    main()
