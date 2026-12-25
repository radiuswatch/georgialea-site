#!/usr/bin/env python3
"""Assemble a ViMax-planned mini drama from 5-second clips (Spark Studios renders).
usage: assemble.py CLIPDIR OUT.mp4 --title "Title" [--music music.mp3] [--sfx FILE@SHOT@SECONDS ...]
CLIPDIR holds c01.mp4 .. cNN.mp4 (tall 720x1280). Clips with sound keep their own audio (talking
scenes, normalized to -18 LUFS); silent clips get silence. Music runs underneath, quieter while
anyone talks. Title shows over the first shot. Final loudness -16 LUFS, no metadata."""
import argparse, glob, os, subprocess, json
ap = argparse.ArgumentParser(); ap.add_argument('dir'); ap.add_argument('out'); ap.add_argument('--title', default='')
ap.add_argument('--no-fade-out', action='store_true', help='skip the closing fade to black (an end card follows)'); ap.add_argument('--music'); ap.add_argument('--sfx', nargs='*', default=[]); ap.add_argument('--font', default=os.path.join(os.path.dirname(__file__), '../../../tools/movie/fonts/LuckiestGuy.ttf'))
a = ap.parse_args()
clips = sorted(glob.glob(os.path.join(a.dir, 'c[0-9][0-9].mp4')))
tmp = os.path.join(os.path.dirname(os.path.abspath(a.out)), '_asm'); os.makedirs(tmp, exist_ok=True)
def run(c): subprocess.run(c, check=True)
def has_audio(f): return bool(subprocess.run(['ffprobe','-v','error','-select_streams','a','-show_entries','stream=index','-of','csv=p=0',f],capture_output=True,text=True).stdout.strip())
_wm = None
def speech_span(f):
    """(start, end) of the spoken words in a clip, from faster-whisper word timings."""
    global _wm
    import numpy as np
    from faster_whisper import WhisperModel
    if _wm is None: _wm = WhisperModel('small', device='cpu', compute_type='int8')
    raw = subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','16000','-f','s16le','-'],capture_output=True).stdout
    au = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    segs, _ = _wm.transcribe(au, word_timestamps=True, language='en')
    w = [x for sg in segs for x in sg.words]
    return (float(w[0].start), float(w[-1].end)) if w else None
def dur(f): return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout)
parts, talk, t = [], [], 0.0
for i, f in enumerate(clips):
    o = f'{tmp}/p{i:02d}.mp4'; d = dur(f)
    vf = 'scale=720:1280,fps=30,format=yuv420p'
    if i == 0 and a.title:
        ttl = a.title.replace("'", "\u2019").replace(':', '\\:')
        vf += (f",drawtext=fontfile='{a.font}':text='{ttl}':fontsize=64:fontcolor=white:borderw=5:bordercolor=0x1d2a5a:"
               f"x=(w-text_w)/2:y=h*0.12:alpha='if(lt(t,0.3),t/0.3,if(lt(t,3.2),1,max(0,(3.7-t)/0.5)))'")
    sp = speech_span(f) if has_audio(f) else None
    if sp:
        # keep only the spoken words (soft 0.12 s edges): video tools add stray room sound / chimes around them
        s0, s1 = max(0, sp[0] - 0.15), min(d, sp[1] + 0.35)
        talk.append((t + s0, t + s1))
        gate = f"volume='if(between(t,{s0:.2f},{s1:.2f}),min(1,min((t-{s0:.2f})/0.12,({s1:.2f}-t)/0.12)),0)':eval=frame"
        run(['ffmpeg','-v','error','-y','-i',f,'-vf',vf,'-af',f'aresample=48000,aformat=channel_layouts=stereo,{gate},loudnorm=I=-18:TP=-2','-t',str(d),'-c:v','libx264','-crf','18','-c:a','aac','-ar','48000',o])
    else:
        run(['ffmpeg','-v','error','-y','-i',f,'-f','lavfi','-i','anullsrc=r=48000:cl=stereo','-vf',vf,'-t',str(d),'-shortest','-c:v','libx264','-crf','18','-c:a','aac','-ar','48000',o])
    parts.append(o); t += d
with open(f'{tmp}/list.txt','w') as fh: fh.writelines(f"file '{p}'\n" for p in parts)
run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',f'{tmp}/list.txt','-c','copy',f'{tmp}/body.mp4'])
total = t
inputs = ['-i', f'{tmp}/body.mp4']; fc = []; mix = ['[0:a]']; k = 1
if a.music:
    inputs += ['-i', a.music]
    # duck the music under talking shots with 0.6 s ramps (no sudden volume jumps at the cuts)
    R = 0.6
    ramps = [f'clip(min((t-{s-R:.2f})/{R},({e+R:.2f}-t)/{R}),0,1)' for s, e in talk]
    duck = ramps[0] if ramps else '0'
    for r in ramps[1:]: duck = f'max({duck},{r})'
    fc.append(f"[{k}:a]atrim=0:{total:.2f},afade=t=in:d=1,afade=t=out:st={total-2.5:.2f}:d=2.5,volume='0.28-0.17*{duck}':eval=frame[m]"); mix.append('[m]'); k += 1
for s in a.sfx:
    path, shot, sec = s.split('@'); start = sum(dur(clips[j]) for j in range(int(shot) - 1)) + float(sec)
    inputs += ['-i', path]; fc.append(f'[{k}:a]adelay={int(start*1000)}|{int(start*1000)},volume=0.9[s{k}]'); mix.append(f'[s{k}]'); k += 1
fc.append(f"{''.join(mix)}amix=inputs={len(mix)}:normalize=0:duration=first,loudnorm=I=-16:TP=-1.5:LRA=11[aout]")
fc.append(f"[0:v]fade=t=in:d=0.6[vout]" if a.no_fade_out else f"[0:v]fade=t=in:d=0.6,fade=t=out:st={total-1:.2f}:d=1[vout]")
run(['ffmpeg','-v','error','-y',*inputs,'-filter_complex',';'.join(fc),'-map','[vout]','-map','[aout]','-map_metadata','-1',
     '-c:v','libx264','-crf','20','-preset','medium','-c:a','aac','-b:a','160k','-movflags','+faststart',a.out])
print(f'{a.out}: {total:.1f}s, {len(clips)} shots, talking at', [f'{s:.1f}' for s, _ in talk])
