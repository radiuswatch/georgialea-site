"""Magic Hands Black Card ad v2 (Joseph 2027-01-01: lips off, "shoe shave", odd transition, add soft music).
Vincent on camera only for lines that pass lip sync (1, 2, 6, 9); lines 3, 4 and 7 are his voice over parlor shots; 5, 8, 10 voiceovers.
Joins between shots sit inside the silences; the one face-to-face join dips through black (no ghosted double)."""
import subprocess, os, re
W = '/tmp/claude-0/s/845978482072/scratchpad/mh'; B = W + '/build'; os.chdir(B)
V = 'scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,format=yuv420p,setsar=1'
A = 'aresample=48000,aformat=channel_layouts=stereo'
ENC = ['-c:v','libx264','-crf','18','-c:a','aac','-b:a','192k']
def run(c): subprocess.run(c, check=True)
def dur(f): return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout)
def quiet(f):
    """(silence at start, silence at end) of a file's sound."""
    e = subprocess.run(['ffmpeg','-i',f,'-af','silencedetect=n=-35dB:d=0.1','-f','null','-'],capture_output=True,text=True).stderr
    st = [float(x) for x in re.findall(r'silence_start: ([\d.]+)', e)]; en = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', e)]
    d = dur(f); head = en[0] if st and st[0] < 0.05 and en else 0.0
    tail = d - st[-1] if st and (len(en) < len(st) or en[-1] >= d - 0.05) else 0.0
    return head, tail
def talk(n, src): run(['ffmpeg','-v','error','-y','-i',f'{W}/{src}','-vf',V,'-af',A,*ENC,f'seg{n}.mp4'])
def broll(n, shots, snd, lead, total):
    """Shots (file, start, seconds) joined with 0.6 s crossfades; the sound (a voiceover, or the sound of a talking take) placed at lead."""
    ins=[]; f=[]
    for i,(s,ss,t) in enumerate(shots): ins += ['-ss',str(ss),'-t',str(t),'-i',f'{W}/{s}']; f.append(f'[{i}:v]{V}[v{i}]')
    last='v0'; off=shots[0][2]
    for i in range(1,len(shots)):
        off-=0.6; f.append(f'[{last}][v{i}]xfade=transition=fade:duration=0.6:offset={off:.3f}[x{i}]'); last=f'x{i}'; off+=shots[i][2]
    k=len(shots); ins += ['-i',f'{W}/{snd}']; ms=int(lead*1000)
    f.append(f'[{k}:a]{A},adelay={ms}|{ms},apad,atrim=0:{total}[a]')
    run(['ffmpeg','-v','error','-y',*ins,'-filter_complex',';'.join(f),'-map',f'[{last}]','-map','[a]','-t',str(total),*ENC,f'seg{n}.mp4'])
talk(1, 'n_IeL2QVJKJgxuhWjg.mp4')          # new take: "Shoe Shine" said clearly, lip sync PASS
# line 2 over a slow push-in on his flyer: the card appears as he introduces it, and no two face shots touch
run(['ffmpeg','-v','error','-y','-loop','1','-t','5.04','-i',f'{W}/intro_card.png','-i',f'{W}/L2.mp4','-filter_complex',
     "[0:v]scale=2160:3840,zoompan=z='1.0+0.06*on/151':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=151:s=1080x1920:fps=30,format=yuv420p,setsar=1[v];"
     f"[1:a]{A}[a]",'-map','[v]','-map','[a]','-t','5.04',*ENC,'seg2.mp4'])
broll(3, [('s_Bu2Ioz5WcoWAlscp.mp4',0,5.04)], 'L3.mp4', 0, 5.04)                       # "Only twenty seven cards..."
broll(4, [('s_ALJ5dP7tf3c3WaMA.mp4',0,5.04)], 'n_WAkAt9I51AZirZfz.mp4', 0, 5.04)        # "...every shoe shine" (new take, said clearly)
broll(5, [('s_xFl1BTXsC7F3KaVF.mp4',0,5.04),('s_ROTLUZ1uXdybcZlt.mp4',2.1,2.9)], 'vo5.mp3', 0.3, 7.34)   # repairs
talk(6, 'L6.mp4')
broll(7, [('n_j1pGIAgE9OCITg1a.mp4',0,5.04)], 'n_LPXKlxWjIxbpy67L.mp4', 0, 5.04)        # double discounts, over the shined shoes
broll(8, [('n_1XbLLMTxNkYH0081.mp4',0,5.04)], 'vo8.mp3', 0.12, 5.04)                    # holiday specials, gentleman admiring his shine
talk(9, 'L9.mp4')
run(['ffmpeg','-v','error','-y','-loop','1','-t','6.8','-i',f'{W}/endcard.png','-i',f'{W}/vo10.mp3','-filter_complex',
     "[0:v]scale=2160:3840,zoompan=z='1+0.03*on/204':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=204:s=1080x1920:fps=30,format=yuv420p,setsar=1[v];"
     f"[1:a]{A},adelay=550|550,apad,atrim=0:6.8[a]",'-map','[v]','-map','[a]','-t','6.8',*ENC,'seg10.mp4'])
TALK = {1, 6, 9}
segs=[f'seg{i}.mp4' for i in range(1,11)]; d=[dur(s) for s in segs]; q=[quiet(s) for s in segs]
ins=sum([['-i',s] for s in segs],[]); f=[]; lv,la='0:v','0:a'; off=d[0]; log=[]
for i in range(1,10):
    x = round(max(0.3, min(0.6, q[i-1][1] + q[i][0] - 0.05)), 2)   # keep the overlap inside the quiet parts
    off -= x; tr = 'fadeblack' if (i in TALK and i+1 in TALK) else 'fade'
    f.append(f'[{lv}][{i}:v]xfade=transition={tr}:duration={x}:offset={off:.3f}[v{i}]')
    f.append(f'[{la}][{i}:a]acrossfade=d={x}:c1=tri:c2=tri[a{i}]')
    lv,la=f'v{i}',f'a{i}'; off+=d[i]; log.append((i, tr, x))
total = off
# soft music under the voice: low, gently ducked while he speaks, fades out with the end card
f.append(f'[{la}]{A},asplit=2[vo][sc]')
f.append(f'[10:a]{A},volume=0.16,afade=t=in:d=1.5,afade=t=out:st={total-2.5:.2f}:d=2.5,atrim=0:{total:.2f}[mu]')
f.append('[mu][sc]sidechaincompress=threshold=0.03:ratio=4:attack=40:release=600[mud]')
f.append('[vo][mud]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000[ao]')
ins += ['-i', f'{W}/music.mp3']
run(['ffmpeg','-v','error','-y',*ins,'-filter_complex',';'.join(f),'-map',f'[{lv}]','-map','[ao]','-c:v','libx264','-crf','19','-pix_fmt','yuv420p',
     '-c:a','aac','-b:a','192k','-movflags','+faststart','-map_metadata','-1','magic-hands-black-card-v2.mp4'])
print('joins', log); print('done', round(dur('magic-hands-black-card-v2.mp4'),2))
