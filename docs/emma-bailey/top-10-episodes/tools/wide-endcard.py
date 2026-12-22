import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
d=sys.argv[1]
im=Image.open(d+'/in/set.png').convert('RGB')
W,H=1280,720
# background: warm dark wood tone from the picture's own colours
bg=Image.new('RGB',(W,H))
top=(46,30,20); bot=(22,14,10)
px=bg.load()
for y in range(H):
    t=y/H
    c=tuple(int(top[i]*(1-t)+bot[i]*t) for i in range(3))
    for x in range(W): px[x,y]=c
# radial glow behind the book
glow=Image.new('L',(W,H),0); g=ImageDraw.Draw(glow); g.ellipse((40,40,700,700),fill=110); glow=glow.filter(ImageFilter.GaussianBlur(120))
bg=Image.composite(Image.new('RGB',(W,H),(120,80,40)),bg,glow)
# the book + box, cropped from the set and feathered into the background
pic=im.crop((0,560,1536,2560)).resize((640,833))
pic=pic.crop((0,56,640,776))  # 640x720
m=Image.new('L',pic.size,0); ImageDraw.Draw(m).rounded_rectangle((30,30,610,690),radius=120,fill=255); m=m.filter(ImageFilter.GaussianBlur(40))
pic.save(d+'/pic.png'); m.save(d+'/mask.png'); bg.save(d+'/bg.png')
# text layer
tx=Image.new('RGBA',(W,H),(0,0,0,0)); dr=ImageDraw.Draw(tx)
F=lambda s: ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Bold.otf',s)
def line(y,s,size,col):
    f=F(size); w=dr.textlength(s,font=f); x=660+(600-w)/2
    dr.text((x+3,y+3),s,font=f,fill=(0,0,0,160)); dr.text((x,y),s,font=f,fill=col)
line(170,'The Magic Book',62,(255,255,255,255))
line(250,'Now on Amazon!',72,(255,210,63,255))
line(420,'Or print it at home instantly:',34,(255,255,255,255))
line(470,'www.doglovers.space',50,(255,210,63,255))
tx.save(d+'/text.png')
# preview still
prev=bg.copy(); prev.paste(pic,(20,0),m); prev.paste(tx,(0,0),tx); prev.save(d+'/preview.jpg',quality=90)
