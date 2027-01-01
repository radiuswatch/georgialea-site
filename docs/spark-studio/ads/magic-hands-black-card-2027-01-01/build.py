"""Vincent's Magic Hands Black Card ad: 10 lines (7 talking, 3 voiceover over shine shots), flyer end card, soft crossfades."""
import subprocess, json, os
W = '/tmp/claude-0/s/845978482072/scratchpad/mh'; B = W + '/build'; os.chdir(B)
V = 'scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,format=yuv420p,setsar=1'
A = 'aresample=48000,aformat=channel_layouts=stereo'
def run(c): subprocess.run(c, check=True)
def dur(f): return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout)
def talk(n, src):
    run(['ffmpeg','-v','error','-y','-i',f'{W}/{src}','-vf',V,'-af',A,'-c:v','libx264','-crf','18','-c:a','aac','-b:a','192k',f'seg{n}.mp4'])
def broll(n, shots, vo, lead, total):
    # shots: list of (file, seconds); joined with 0.6 s crossfades, voiceover placed at lead
    ins=[]; f=[]
    for i,(s,ss,t) in enumerate(shots): ins += ['-ss',str(ss),'-t',str(t),'-i',f'{W}/{s}']; f.append(f'[{i}:v]{V}[v{i}]')
    last='v0'; off=shots[0][2]
    for i in range(1,len(shots)):
        off-=0.6; f.append(f'[{last}][v{i}]xfade=transition=fade:duration=0.6:offset={off:.3f}[x{i}]'); last=f'x{i}'; off+=shots[i][2]
    k=len(shots); ins += ['-i',f'{W}/{vo}']
    f.append(f'[{k}:a]{A},adelay={int(lead*1000)}|{int(lead*1000)},apad,atrim=0:{total}[a]')
    run(['ffmpeg','-v','error','-y',*ins,'-filter_complex',';'.join(f),'-map',f'[{last}]','-map','[a]','-t',str(total),'-c:v','libx264','-crf','18','-c:a','aac','-b:a','192k',f'seg{n}.mp4'])
talk(1,'L1.mp4'); talk(2,'L2.mp4'); talk(3,'L3.mp4'); talk(6,'L6.mp4'); talk(7,'L7.mp4'); talk(9,'L9.mp4')
# line 4: Vincent for the first 2.2 s, then cut away to the suited man's shine while he keeps talking (mouth hangs open in a pause)
run(['ffmpeg','-v','error','-y','-i',f'{W}/L4.mp4','-i',f'{W}/s_Bu2Ioz5WcoWAlscp.mp4','-filter_complex',
     f'[0:v]{V}[a0];[1:v]{V}[b0];[a0][b0]xfade=transition=fade:duration=0.5:offset=1.9[v];[0:a]{A}[a]',
     '-map','[v]','-map','[a]','-t','5.04','-c:v','libx264','-crf','18','-c:a','aac','-b:a','192k','seg4.mp4'])
broll(5, [('s_xFl1BTXsC7F3KaVF.mp4',0,5.04),('s_ROTLUZ1uXdybcZlt.mp4',2.1,2.9)], 'vo5.mp3', 0.3, 7.34)
broll(8, [('s_ALJ5dP7tf3c3WaMA.mp4',0,5.04),('s_ROTLUZ1uXdybcZlt.mp4',3.8,1.2)], 'vo8.mp3', 0.25, 5.64)
# end card: flyer with a slow gentle push-in; line 10 spoken over it
run(['ffmpeg','-v','error','-y','-loop','1','-t','6.8','-i',f'{W}/endcard.png','-i',f'{W}/vo10.mp3','-filter_complex',
     "[0:v]scale=2160:3840,zoompan=z='1+0.03*on/204':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=204:s=1080x1920:fps=30,format=yuv420p,setsar=1[v];"
     f"[1:a]{A},adelay=550|550,apad,atrim=0:6.8[a]",'-map','[v]','-map','[a]','-t','6.8','-c:v','libx264','-crf','18','-c:a','aac','-b:a','192k','seg10.mp4'])
xf = {1:0.6, 2:0.54, 3:0.41, 4:0.52, 5:0.6, 6:0.6, 7:0.6, 8:0.5, 9:0.6}   # join after segment n; kept inside the silences
segs=[f'seg{i}.mp4' for i in range(1,11)]; d=[dur(s) for s in segs]
ins=sum([['-i',s] for s in segs],[]); f=[]; lv,la='0:v','0:a'; off=d[0]
for i in range(1,10):
    x=xf[i]; off-=x
    f.append(f'[{lv}][{i}:v]xfade=transition=fade:duration={x}:offset={off:.3f}[v{i}]')
    f.append(f'[{la}][{i}:a]acrossfade=d={x}:c1=tri:c2=tri[a{i}]')
    lv,la=f'v{i}',f'a{i}'; off+=d[i]
f.append(f'[{la}]loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000[ao]')
run(['ffmpeg','-v','error','-y',*ins,'-filter_complex',';'.join(f),'-map',f'[{lv}]','-map','[ao]','-c:v','libx264','-crf','19','-preset','medium','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart','-map_metadata','-1','magic-hands-black-card.mp4'])
print('done', round(dur('magic-hands-black-card.mp4'),2))
