set -e
seg(){ # img dur out zoomrate
 ffmpeg -v error -y -loop 1 -framerate 30 -t $2 -i $1 -vf "scale=1440:2560,zoompan=z='1+$4*on':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=720x1280:fps=30,format=yuv420p" -c:v libx264 -crf 18 -preset fast -r 30 $3; }
seg f/s1.png 7.92 v1.mp4 0.0006
seg f/s2.png 1.83 v2.mp4 0.0012
seg f/s3.png 1.85 v3.mp4 0.0012
seg f/s4.png 1.84 v4.mp4 0.0012
seg f/m_L_base.png 0.6 m0.mp4 0.0005
seg f/m_L0.png 0.6 m1.mp4 0.0005
seg f/m_L1.png 0.6 m2.mp4 0.0005
seg f/m_L2.png 0.6 m3.mp4 0.0005
seg f/m_L3.png 1.0 m4.mp4 0.0005
seg f/s6.png 5.80 v6.mp4 0.0004
seg f/s7.png 5.96 v7.mp4 0.0005
printf "file '%s'\n" v1.mp4 v2.mp4 v3.mp4 v4.mp4 m0.mp4 m1.mp4 m2.mp4 m3.mp4 m4.mp4 v6.mp4 v7.mp4 > list.txt
ffmpeg -v error -y -f concat -safe 0 -i list.txt -c copy body_v.mp4
M=/tmp/claude-0/s/845978482072/scratchpad/gap/music.mp3
ffmpeg -v error -y -i body_v.mp4 -i f/labels.png -i emma.wav -i bark.mp3 -i $M -filter_complex \
"[0:v][1:v]overlay=0:0,format=yuv420p[v];[2:a]aresample=48000,volume=1.0[e];[3:a]aresample=48000,adelay=27300|27300,volume=0.9[b];[4:a]aresample=48000,volume=0.12,afade=t=out:st=27.4:d=1.2[m];[e][b][m]amix=inputs=3:normalize=0:duration=first[a0];[a0]apad=whole_dur=28.6[a]" \
 -map "[v]" -map "[a]" -t 28.6 -c:v libx264 -crf 18 -preset fast -c:a aac -b:a 192k -ar 48000 body.mp4
ffmpeg -v error -y -i body.mp4 -i /home/user/georgialea-site/review/parent-ad/emma-parents-amazon-v6.mp4 -filter_complex \
"[0:v]fps=30,setsar=1[v0];[1:v]fps=30,scale=720:1280,setsar=1[v1];[0:a]aresample=48000[a0];[1:a]aresample=48000[a1];[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a]" \
 -map "[v]" -map "[a]" -c:v libx264 -crf 20 -preset fast -c:a aac -b:a 192k -movflags +faststart bible-ad.mp4
ffprobe -v error -show_entries format=duration -of csv=p=0 bible-ad.mp4
