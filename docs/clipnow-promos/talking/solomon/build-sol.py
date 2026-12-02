import json,re,subprocess,sys
H='../../hed'
def ts(t):
    h=int(t//3600);m=int(t%3600//60);s=t%60; return f"{h}:{m:02d}:{s:05.2f}"
DIS="Solomon Reed is an AI-generated creator. Traditional practices, not medical advice. Always consult your physician."
for f in sys.argv[1:]:
    w=json.load(open(f+'-words.json')); chunks=[];cur=[]
    for x in w:
        cur.append(x)
        if len(cur)>=3 or re.search(r'[.?!:,]"?$',x[0]): chunks.append(cur);cur=[]
    if cur: chunks.append(cur)
    L=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f+'-raw.mp4']))
    ev=[]
    for i,c in enumerate(chunks):
        s=c[0][1]; e=chunks[i+1][0][1] if i+1<len(chunks) else min(c[-1][2]+0.4,L)
        if e-s>1.6 and i+1<len(chunks): e=min(e,c[-1][2]+0.35)
        txt=' '.join(x[0] for x in c).upper()
        ev.append(f"Dialogue: 0,{ts(s)},{ts(e)},Cap,,0,0,0,,{{\\fad(60,0)}}{txt}")
    ev.append(f"Dialogue: 1,{ts(0)},{ts(L)},Dis,,0,0,0,,{DIS}")
    ass=f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Inter,74,&H00FFFFFF,&H00FFFFFF,&H00122012,&H80000000,-1,0,0,0,100,100,0,0,1,7,2,2,90,90,300,1
Style: Dis,Inter,30,&H00F0E6F0,&H00FFFFFF,&H00000000,&H90101810,0,0,0,0,100,100,0,0,3,10,0,2,120,120,70,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""+'\n'.join(ev)+'\n'
    open(f+'.ass','w').write(ass)
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-i',f+'-raw.mp4','-i',H+'/../zad/badges.png','-loop','1','-t','3','-framerate','30','-i','solomon-endcard.png','-f','lavfi','-t','3','-i','anullsrc=r=48000:cl=stereo',
      '-filter_complex',f"[0:v]fps=30,split[a][b];[a]scale=-2:1920,crop=1080:1920,boxblur=30:3,eq=brightness=-0.18[bg];[b]scale=1080:1350,setsar=1[fg];[bg][fg]overlay=0:180,setsar=1[s];[s][1:v]overlay=0:0,ass={f}.ass,format=yuv420p,settb=1/30[m];[2:v]scale=1080:1920,setsar=1,fps=30,format=yuv420p,settb=1/30[e];[m][e]xfade=transition=fade:duration=0.4:offset={L-0.4:.3f}[v];[0:a]aresample=48000,aformat=channel_layouts=stereo[a0];[a0][3:a]acrossfade=d=0.4[au]",
      '-map','[v]','-map','[au]','-c:v','libx264','-b:v','2300k','-maxrate','2800k','-bufsize','4600k','-preset','medium','-c:a','aac','-b:a','128k','-movflags','+faststart',f'solomon-talk.mp4'],check=True)
    print(f, subprocess.check_output(['ls','-la',f'solomon-talk.mp4']).decode().split()[4])
