from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os
P='/home/user/georgialea-site/docs/creator-books/bible-adventures/out'; W,H=720,1280
F='/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'
def font(s): return ImageFont.truetype(F,s)
def bg():
    im=Image.new('RGB',(W,H)); d=ImageDraw.Draw(im)
    for y in range(H):
        t=y/H; d.line([(0,y),(W,y)],fill=(int(255-40*t),int(246-30*t),int(220+10*t)))
    return im
def ctext(d,y,s,f,fill='#1c4485',stroke=0,sf='white'):
    w=d.textlength(s,font=f); d.text(((W-w)/2,y),s,font=f,fill=fill,stroke_width=stroke,stroke_fill=sf)
def page(src,w=660,y=None):
    im=Image.open(src).convert('RGB'); h=int(w*im.height/im.width); im=im.resize((w,h),Image.LANCZOS)
    c=bg(); sh=Image.new('RGBA',(w+30,h+30),(0,0,0,0)); ImageDraw.Draw(sh).rectangle([15,15,w+15,h+15],fill=(0,0,0,90))
    sh=sh.filter(ImageFilter.GaussianBlur(10)); y=(H-h)//2 if y is None else y
    c.paste(sh,((W-w)//2-15+6,y-15+8),sh); c.paste(im,((W-w)//2,y)); return c
os.makedirs('f',exist_ok=True)
# 1 cover
cv=Image.open(f'{P}/cover.png').convert('RGB').resize((W,int(W*3300/2550)),Image.LANCZOS)
c=bg(); c.paste(cv,(0,(H-cv.height)//2)); c.save('f/s1.png')
# 2-4 flips
for i,n in enumerate((5,10,14)): page(f'{P}/pg/p-{n:03d}.png').save(f'f/s{2+i}.png')
# 5 manger color stages
for k in ('L_base','L0','L1','L2','L3'): page(f'ac/{k}.png').save(f'f/m_{k}.png')
# 6 grid + verse
c=bg(); d=ImageDraw.Draw(c); tw=210; th=int(tw*3300/2550)
for i,n in enumerate((5,10,14,19,23,31)):
    t=Image.open(f'{P}/pg/p-{n:03d}.png').convert('RGB').resize((tw,th),Image.LANCZOS)
    x=20+(i%3)*(tw+25); y=150+(i//3)*(th+25); d.rectangle([x-4,y-4,x+tw+4,y+th+4],fill='white',outline='#c9b98a',width=2); c.paste(t,(x,y))
ctext(d,60,'30 Bible stories to color',font(46))
y=150+2*(th+25)+30
ctext(d,y,'“Suffer little children,',font(42),fill='#7a4b00'); ctext(d,y+54,'and forbid them not,',font(42),fill='#7a4b00'); ctext(d,y+108,'to come unto me”',font(42),fill='#7a4b00')
ctext(d,y+172,'Matthew 19:14',font(30),fill='#7a4b00')
c.save('f/s6.png')
# 7 end card
c=bg(); cvs=cv.resize((520,int(520*3300/2550)),Image.LANCZOS); c.paste(cvs,((W-520)//2,120)); d=ImageDraw.Draw(c)
y=120+cvs.height+40
ctext(d,y,'doglovers.space',font(58)); ctext(d,y+80,'Coming soon on Amazon',font(38),fill='#7a4b00')
c.save('f/s7.png')
# labels overlay
o=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(o); f=font(24)
for x,s in ((20,'#ad'),(W-20-d.textlength('AI-generated',font=f),'AI-generated')):
    w=d.textlength(s,font=f); d.rounded_rectangle([x-10,20,x+w+10,58],10,fill=(0,0,0,120)); d.text((x,25),s,font=f,fill='white')
o.save('f/labels.png')
