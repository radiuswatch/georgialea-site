# Banner + end tag for talking Emma Safety Tips (Joseph 2026-12-17: "add the intro ending tag same as the ... tips").
# Same look as shorts/safety/lib.py: yellow "BAILEY'S SAFETY TIP" banner the whole time, a white title box for the
# first 3 s, and for the last 3.2 s the closing line plus the "Subscribe: @Coloryourdog" tag. Runs in the Higgsfield sandbox.
# Evie's closing line (free, reused): cut it from an existing safety tip that ends with the same words, e.g. the
# frozen-ponds tip from 11.4 s ("Safe and smart, just like Emma and Bailey") or loose-dogs from 12.1 s ("Calm and safe ...").
# Play it 0.5 s after Emma's last word (find it with whisper word timestamps), freeze the last frame (tpad clone) so
# the video ends 0.9 s after Evie, and show the end card from Emma's last word. See README 'Talking Emma Safety Tips'.
# Usage: python3 tag.py   (edit TIPS), then the ffmpeg line printed for each tip.
from PIL import Image, ImageDraw, ImageFont
F='/usr/share/fonts/truetype/higgsfield/Montserrat-ExtraBold.ttf'
f=lambda n: ImageFont.truetype(F,n); W,H=1080,1920; G=(30,95,40); Y=(253,216,53)
def wrap(d,s,font,maxw):
    out=[];line=''
    for w in s.split():
        t=(line+' '+w).strip()
        if d.textlength(t,font=font)<=maxw: line=t
        else: out.append(line); line=w
    out.append(line); return out
def card(name,top,big=None,foot=None):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle([60,70,W-60,190],40,fill=Y)
    tw=d.textlength(top,font=f(58)); d.text(((W-tw)/2,93),top,font=f(58),fill=G)
    if big:
        lines=wrap(d,big,f(70),W-180); h=len(lines)*86+70
        y0=H-260-h; d.rounded_rectangle([60,y0,W-60,y0+h],44,fill=(255,255,255,240))
        for i,l in enumerate(lines):
            lw=d.textlength(l,font=f(70)); d.text(((W-lw)/2,y0+35+i*86),l,font=f(70),fill=G)
    if foot:
        fw=d.textlength(foot,font=f(44)); d.rounded_rectangle([(W-fw)/2-30,H-200,(W+fw)/2+30,H-120],36,fill=Y); d.text(((W-fw)/2,H-190),foot,font=f(44),fill=G)
    d.text((W-330,H-60),'AI-animated',font=f(30),fill=(255,255,255))
    im.save(name+'.png')
T="BAILEY'S SAFETY TIP"; FT='Subscribe: @Coloryourdog'
TIPS=[('dog','Meeting a new dog','Calm and safe, just like Emma & Bailey!'),
      ('ice','Stay off frozen ponds','Safe and smart, just like Emma & Bailey!')]
for k,title,end in TIPS:
    card(k+'_in',T,title); card(k+'_mid',T); card(k+'_end',T,end,FT)
    print(f"""D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 tip-{k}.mp4); E=$(python3 -c "print(round($D-3.2,2))"); ffmpeg -y -i tip-{k}.mp4 -i {k}_in.png -i {k}_mid.png -i {k}_end.png -filter_complex "[0:v][1:v]overlay=0:0:enable='lt(t,3)'[a];[a][2:v]overlay=0:0:enable='between(t,3,$E)'[b];[b][3:v]overlay=0:0:enable='gt(t,$E)'[v]" -map "[v]" -map 0:a -c:v libx264 -crf 19 -preset fast -pix_fmt yuv420p -c:a copy -movflags +faststart tag-{k}.mp4""")
