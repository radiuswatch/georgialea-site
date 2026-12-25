#!/usr/bin/env python3
"""Prepare mini-drama clips for assemble.py (docs/spark-studio/vimax/assemble.py).
usage: prep.py IN_DIR OUT_DIR [--trim c06=0-1.8 ...] [--caption c01="Atlanta, Georgia."@bottom ...]
- Talking clips (with sound) are cut to their spoken words: 0.25 s before the first word, 0.6 s after the last
  (talking-photo renders run to a fixed length with a silent tail).
- --trim keeps only START-END seconds of a clip (used to cut away the bad part a QA check found).
- --caption burns a small serif caption at the bottom (or @top) of that clip, fading in and out.
Every clip is re-encoded (720x1280, 30 fps) with no metadata, so supplier tags never ship."""
import argparse, glob, os, subprocess, re
ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('dst')
ap.add_argument('--trim', nargs='*', default=[]); ap.add_argument('--caption', nargs='*', default=[])
ap.add_argument('--font', default='/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf')
a = ap.parse_args(); os.makedirs(a.dst, exist_ok=True)
trims = {k: tuple(map(float, v.split('-'))) for k, v in (t.split('=') for t in a.trim)}
caps = {}
for c in a.caption:
    k, v = c.split('=', 1); pos = 'bottom'
    m = re.match(r'(.*)@(top|bottom)$', v)
    if m: v, pos = m.group(1), m.group(2)
    caps[k] = (v.strip('"'), pos)
def dur(f): return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout)
def has_audio(f): return bool(subprocess.run(['ffprobe','-v','error','-select_streams','a','-show_entries','stream=index','-of','csv=p=0',f],capture_output=True,text=True).stdout.strip())
_wm = None
def words(f):
    global _wm
    import numpy as np
    from faster_whisper import WhisperModel
    if _wm is None: _wm = WhisperModel('small', device='cpu', compute_type='int8')
    raw = subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','16000','-f','s16le','-'],capture_output=True).stdout
    w = [x for s in _wm.transcribe(np.frombuffer(raw, np.int16).astype(np.float32) / 32768, word_timestamps=True, language='en')[0] for x in s.words]
    return (float(w[0].start), float(w[-1].end)) if w else None
for f in sorted(glob.glob(os.path.join(a.src, 'c[0-9][0-9].mp4'))):
    k = os.path.basename(f)[:3]; d = dur(f); s0, s1 = 0.0, d
    if k in trims: s0, s1 = trims[k]
    elif has_audio(f):
        sp = words(f)
        if sp: s0, s1 = max(0, sp[0] - 0.25), min(d, sp[1] + 0.6)
    L = s1 - s0
    vf = 'scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280,fps=30,format=yuv420p'
    if k in caps:
        txt, pos = caps[k]; txt = txt.replace("'", "\u2019").replace(':', '\\:')
        y = 'h*0.80' if pos == 'bottom' else 'h*0.10'
        vf += (f",drawtext=fontfile='{a.font}':text='{txt}':fontsize=42:fontcolor=white:borderw=3:bordercolor=black@0.7:"
               f"x=(w-text_w)/2:y={y}:alpha='if(lt(t,0.4),t/0.4,if(lt(t,{L-0.5:.2f}),1,max(0,({L:.2f}-t)/0.5)))'")
    cmd = ['ffmpeg','-v','error','-y','-ss',f'{s0:.2f}','-t',f'{L:.2f}','-i',f,'-vf',vf,'-map_metadata','-1','-c:v','libx264','-crf','18','-preset','medium']
    cmd += ['-c:a','aac','-ar','48000'] if has_audio(f) else ['-an']
    subprocess.run(cmd + [os.path.join(a.dst, k + '.mp4')], check=True)
    print(f'{k}: {s0:.2f}-{s1:.2f} ({L:.1f} s){" + caption" if k in caps else ""}')
