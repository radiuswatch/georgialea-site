#!/usr/bin/env bash
# Cut list used for the first movie (2026-12-18), run in a work folder holding: ep1.mp4 (Episode 1 final), poster.png,
# c01..c10.mp4 (child clips, c03 = preview scene), v1..v4.wav (Evie: welcome, cabin, bridge, end message), endmsg.png,
# roll.png + creditsbg.png (credits). Output movie.mp4; then compress: CRF 23, maxrate 2500k, loudnorm I=-16 TP=-1.5.
set -e  # see movie/README.md "First test order" for the outline
M=/home/user/georgialea-site/docs/emma-bailey/music/1-berry-woods-theme.mp3
V="fps=24,scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280,setsar=1,format=yuv420p"
ENC="-c:v libx264 -crf 19 -preset medium -c:a aac -b:a 160k -ar 48000 -ac 2"
mkdir -p seg
# A: theme song (Episode 1 opener) then poster under the song's last word
ffmpeg -v error -y -i ep1.mp4 -loop 1 -t 4.5 -i poster.png -filter_complex \
 "[0:v]trim=0:27.08,setpts=PTS-STARTPTS,$V[a];[1:v]scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280,zoompan=z='1+0.0007*on':d=108:s=720x1280:fps=24,setsar=1,format=yuv420p[p];[a][p]concat=n=2:v=1:a=0[v];[0:a]atrim=0:28.9,asetpts=PTS-STARTPTS,afade=t=out:st=28.4:d=0.5,apad=whole_dur=31.58[au]" \
 -map "[v]" -map "[au]" -t 31.58 $ENC seg/01.mp4
# clip helper: clips with narration + music bed
nar(){ # out, narration wav, delay, clips...
 out=$1; w=$2; dl=$3; shift 3; n=$#; ins=""; fc=""; i=0
 for c in "$@"; do ins="$ins -i $c"; fc="$fc[$i:v]$V[v$i];[$i:a]aresample=48000,aformat=channel_layouts=stereo[a$i];"; i=$((i+1)); done
 cat=""; for j in $(seq 0 $((n-1))); do cat="$cat[v$j][a$j]"; done
 ffmpeg -v error -y $ins -i $w -i $M -filter_complex "$fc${cat}concat=n=$n:v=1:a=1[v][ca];[ca]volume=0.45[c];[$n:a]aresample=48000,aformat=channel_layouts=stereo,adelay=${dl}|${dl},volume=1.6[nv];[$((n+1)):a]volume=0.22,afade=t=in:d=0.6[m];[c][nv][m]amix=inputs=3:duration=first:normalize=0[au]" -map "[v]" -map "[au]" $ENC $out; }
plain(){ out=$1; shift; n=$#; ins=""; fc=""; i=0
 for c in "$@"; do ins="$ins -i $c"; fc="$fc[$i:v]$V[v$i];[$i:a]aresample=48000,aformat=channel_layouts=stereo[a$i];"; i=$((i+1)); done
 cat=""; for j in $(seq 0 $((n-1))); do cat="$cat[v$j][a$j]"; done
 ffmpeg -v error -y $ins -i $M -filter_complex "$fc${cat}concat=n=$n:v=1:a=1[v][ca];[ca]volume=0.6[c];[$n:a]volume=0.25,afade=t=in:d=0.6[m];[c][m]amix=inputs=2:duration=first:normalize=0[au]" -map "[v]" -map "[au]" $ENC $out; }
ep(){ ffmpeg -v error -y -ss $2 -to $3 -i ep1.mp4 -vf "$V" -af "aresample=48000,afade=t=in:d=0.15" $ENC $1; }
nar seg/02.mp4 v1.wav 300 c01.mp4 c02.mp4 c03.mp4
ep seg/03.mp4 31.58 51.667
nar seg/04.mp4 v2.wav 200 c04.mp4 c05.mp4
ep seg/05.mp4 51.667 79.292
plain seg/06.mp4 c06.mp4
ep seg/07.mp4 79.292 127.6
nar seg/08.mp4 v3.wav 400 c07.mp4 c08.mp4
plain seg/09.mp4 c09.mp4 c10.mp4
# end message card with Evie
ffmpeg -v error -y -loop 1 -t 10 -i endmsg.png -i v4.wav -i $M -filter_complex "[0:v]zoompan=z='1+0.0004*on':d=240:s=720x1280:fps=24,setsar=1,format=yuv420p,fade=t=in:d=0.6,fade=t=out:st=9.4:d=0.6[v];[1:a]aresample=48000,aformat=channel_layouts=stereo,adelay=700|700,volume=1.6[n];[2:a]atrim=18:28,asetpts=PTS-STARTPTS,volume=0.22,afade=t=in:d=1[m];[n][m]amix=inputs=2:duration=longest:normalize=0,atrim=0:10[au]" -map "[v]" -map "[au]" -t 10 $ENC seg/10.mp4
# credits roll over the sing-along theme
RH=$(python3 -c "from PIL import Image;print(Image.open('roll.png').height)")
ffmpeg -v error -y -loop 1 -t 28.9 -i creditsbg.png -loop 1 -t 28.9 -i roll.png -i ep1.mp4 -filter_complex "[0:v]setsar=1[b];[1:v]format=rgba[r];[b][r]overlay=x=0:y='-(t/28.9)*($RH-1280)':shortest=1,fps=24,format=yuv420p,fade=t=in:d=0.6,fade=t=out:st=27.9:d=1[v];[2:a]atrim=0:28.9,asetpts=PTS-STARTPTS,aresample=48000,afade=t=out:st=27.6:d=1.3[au]" -map "[v]" -map "[au]" -t 28.9 $ENC seg/11.mp4
ls seg/*.mp4 | sed "s/^/file '/;s/$/'/" > list.txt
ffmpeg -v error -y -f concat -safe 0 -i list.txt -c:v libx264 -crf 20 -preset medium -c:a aac -b:a 160k -movflags +faststart movie.mp4
for f in seg/*.mp4; do printf "%s " $f; ffprobe -v error -show_entries format=duration -of csv=p=0 $f; done
ffprobe -v error -show_entries format=duration,size -of compact movie.mp4
