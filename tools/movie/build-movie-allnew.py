#!/usr/bin/env python3
# All-new birthday movie cut (5 min). Run in a folder holding c01..c54.mp4, cP.mp4 (preview scene), v0..v13.wav,
# theme.wav (sung theme), poster.png, endmsg.png, creditsbg.png, roll.png. Output movie.mp4.
import subprocess, os
MU='/home/user/georgialea-site/docs/emma-bailey/music/'
V="fps=24,scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280,setsar=1,format=yuv420p"
ENC=["-c:v","libx264","-crf","19","-preset","medium","-c:a","aac","-b:a","160k","-ar","48000","-ac","2"]
os.makedirs('seg',exist_ok=True)
def run(a): subprocess.run(["ffmpeg","-v","error","-y"]+a,check=True)
def section(out, clips, music, lines, clipvol=0.35, musvol=0.22):
    n=len(clips); ins=[]; fc=""
    for i,c in enumerate(clips):
        ins+=["-i",c]; fc+=f"[{i}:v]trim=0:5,setpts=PTS-STARTPTS,{V}[v{i}];[{i}:a]atrim=0:5,asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo[a{i}];"
    fc+="".join(f"[v{i}][a{i}]" for i in range(n))+f"concat=n={n}:v=1:a=1[v][ca];[ca]volume={clipvol}[c];"
    ins+=["-stream_loop","-1","-i",MU+music]; mi=n; fc+=f"[{mi}:a]volume={musvol},afade=t=in:d=0.8[m];"
    mix="[c][m]"
    for k,(w,t) in enumerate(lines):
        ins+=["-i",w]; j=n+1+k; ms=int(t*1000)
        fc+=f"[{j}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={ms}|{ms},volume=1.6[n{k}];"; mix+=f"[n{k}]"
    dur=5*n
    fc+=f"{mix}amix=inputs={2+len(lines)}:duration=first:normalize=0,atrim=0:{dur},afade=t=out:st={dur-0.6}:d=0.6[au]"
    run(ins+["-filter_complex",fc,"-map","[v]","-map","[au]","-t",str(dur)]+ENC+[out])
C=lambda *r:[f"c{i:02d}.mp4" for i in r]
# 01 opener: six new scenes under the sung theme
ins=[];fc=""
for i,c in enumerate(C(1,2,3,4,5,6)): ins+=["-i",c]; fc+=f"[{i}:v]trim=0:5,setpts=PTS-STARTPTS,{V}[v{i}];"
fc+="".join(f"[v{i}]" for i in range(6))+"concat=n=6:v=1:a=0,fade=t=in:d=0.8[v];[6:a]atrim=0:30,asetpts=PTS-STARTPTS,afade=t=out:st=29.2:d=0.8[au]"
run(ins+["-i","theme.wav","-filter_complex",fc,"-map","[v]","-map","[au]","-t","30"]+ENC+["seg/01.mp4"])
# 02 title poster with Evie
run(["-loop","1","-t","5.5","-i","poster.png","-i","v0.wav","-i",MU+"1-berry-woods-theme.mp3","-filter_complex",
 f"[0:v]scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280,fps=24,setsar=1,format=yuv420p,fade=t=in:d=0.4,fade=t=out:st=5.0:d=0.5[v];[1:a]aresample=48000,aformat=channel_layouts=stereo,adelay=200|200,volume=1.6[n];[2:a]volume=0.25[m];[n][m]amix=inputs=2:duration=longest:normalize=0,atrim=0:5.5,afade=t=out:st=5:d=0.5[au]",
 "-map","[v]","-map","[au]","-t","5.5"]+ENC+["seg/02.mp4"])
section("seg/03.mp4",C(7,8,9,10,11,12,13),"1-berry-woods-theme.mp3",[("v1.wav",0.4),("v2.wav",10.4)])
section("seg/04.mp4",C(14,15,16,17,18,19,20,21),"1-berry-woods-theme.mp3",[("v3.wav",0.4),("v4.wav",15.4)])
section("seg/05.mp4",C(22,23,24,25,26,27),"6-hero-march.mp3",[("v5.wav",0.4)])
section("seg/06.mp4",C(28,29,30,31,32,33),"3-storm-chase.mp3",[("v6.wav",0.4),("v7.wav",15.4)])
section("seg/07.mp4",C(34,35)+["cP.mp4"]+C(36,37,38,39,40,41,42),"6-hero-march.mp3",[("v8.wav",0.4),("v9.wav",15.4)])
section("seg/08.mp4",C(43,44,45,46,47,48,49,50),"1-berry-woods-theme.mp3",[("v10.wav",0.4),("v11.wav",25.4)])
section("seg/09.mp4",C(51,52,53,54),"2-sleepy-berries.mp3",[("v12.wav",0.4)])
# 10 end message with Evie
run(["-loop","1","-t","9","-i","endmsg.png","-i","v13.wav","-i",MU+"2-sleepy-berries.mp3","-filter_complex",
 "[0:v]fps=24,setsar=1,format=yuv420p,fade=t=in:d=0.6,fade=t=out:st=8.4:d=0.6[v];[1:a]aresample=48000,aformat=channel_layouts=stereo,adelay=800|800,volume=1.6[n];[2:a]atrim=10:19,asetpts=PTS-STARTPTS,volume=0.22,afade=t=in:d=1[m];[n][m]amix=inputs=2:duration=longest:normalize=0,atrim=0:9,afade=t=out:st=8.3:d=0.7[au]",
 "-map","[v]","-map","[au]","-t","9"]+ENC+["seg/10.mp4"])
# 11 credits roll over the sung theme's second half
from PIL import Image; RH=Image.open('roll.png').height; D=15
run(["-loop","1","-t",str(D),"-i","creditsbg.png","-loop","1","-t",str(D),"-i","roll.png","-i","theme.wav","-filter_complex",
 f"[0:v]setsar=1[b];[1:v]format=rgba[r];[b][r]overlay=x=0:y='-(t/{D})*({RH}-1280)':shortest=1,fps=24,format=yuv420p,fade=t=in:d=0.6,fade=t=out:st={D-1}:d=1[v];[2:a]atrim=15.5:30.5,asetpts=PTS-STARTPTS,aresample=48000,afade=t=in:d=0.5,afade=t=out:st={D-1.3}:d=1.3[au]",
 "-map","[v]","-map","[au]","-t",str(D)]+ENC+["seg/11.mp4"])
open('list.txt','w').write("".join(f"file 'seg/{i:02d}.mp4'\n" for i in range(1,12)))
run(["-f","concat","-safe","0","-i","list.txt","-c:v","libx264","-crf","23","-maxrate","2500k","-bufsize","5000k","-preset","medium",
     "-af","loudnorm=I=-16:TP=-1.5","-c:a","aac","-b:a","160k","-ar","48000","-movflags","+faststart","movie.mp4"])
for i in range(1,12):
    print(i, subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f"seg/{i:02d}.mp4"],capture_output=True,text=True).stdout.strip())
print(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration,size","-of","compact","movie.mp4"],capture_output=True,text=True).stdout)
