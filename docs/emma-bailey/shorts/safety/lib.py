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
def card(name,top,big,num=None,foot=None):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle([60,70,W-60,190],40,fill=Y); 
    tw=d.textlength(top,font=f(58)); d.text(((W-tw)/2,93),top,font=f(58),fill=G)
    lines=wrap(d,big,f(70),W-340 if num else W-180); h=len(lines)*86+70
    y0=H-260-h; d.rounded_rectangle([60,y0,W-60,y0+h],44,fill=(255,255,255,240))
    x=150 if not num else 230
    if num:
        d.ellipse([90,y0+h/2-65,220,y0+h/2+65],fill=Y); nw=d.textlength(num,font=f(90)); d.text((155-nw/2,y0+h/2-55),num,font=f(90),fill=G)
    for i,l in enumerate(lines):
        if num: d.text((x+10,y0+35+i*86),l,font=f(70),fill=G)
        else:
            lw=d.textlength(l,font=f(70)); d.text(((W-lw)/2,y0+35+i*86),l,font=f(70),fill=G)
    if foot:
        fw=d.textlength(foot,font=f(44)); d.rounded_rectangle([(W-fw)/2-30,H-200,(W+fw)/2+30,H-120],36,fill=Y); d.text(((W-fw)/2,H-190),foot,font=f(44),fill=G)
    d.text((W-330,H-60),'AI-animated',font=f(30),fill=(255,255,255))
    im.save(name+'.png')
