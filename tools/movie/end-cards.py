from PIL import Image, ImageFilter, ImageDraw, ImageFont, ImageEnhance
F='/home/user/georgialea-site/docs/listing-videos/fonts/Montserrat-ExtraBold.ttf'
def bg(src):
    im=Image.open(src).convert('RGB'); w,h=im.size; s=max(720/w,1280/h)
    im=im.resize((round(w*s),round(h*s))); W,H=im.size; im=im.crop(((W-720)//2,(H-1280)//2,(W-720)//2+720,(H-1280)//2+1280))
    im=im.filter(ImageFilter.GaussianBlur(14)); return ImageEnhance.Brightness(im).enhance(0.55)
def ctext(d,y,t,size,fill):
    f=ImageFont.truetype(F,size); w=d.textlength(t,font=f)
    d.text(((720-w)/2,y),t,font=f,fill=fill,stroke_width=3,stroke_fill=(30,20,10)); return y+size*1.25
# end message
im=bg('k51.png'); d=ImageDraw.Draw(im)
y=ctext(d,440,'A message for Joseph',40,(255,210,80)); y+=50
for line in ['\u201cHappy birthday','ToJo\u201d']: y=ctext(d,y,line,72,(255,255,255))
hf=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',64); hw=d.textlength('\u2665',font=hf); d.text(((720-hw)/2,y+50),'\u2665',font=hf,fill=(255,110,120)); im.save('endmsg.png')
bg('k54.png').save('creditsbg.png')
# credits roll (transparent, starts below the screen)
lines=[('Joseph',64,(255,210,80)),('in',36,(255,255,255)),("Bailey's Big",56,(255,255,255)),('Birthday Party',56,(255,255,255)),None,
 ('Starring',34,(255,210,80)),('Joseph',50,(255,255,255)),None,('With',34,(255,210,80)),('Emma',46,(255,255,255)),('Bailey',46,(255,255,255)),None,
 ('Narrated by',34,(255,210,80)),('Evie',46,(255,255,255)),None,('Special guests',34,(255,210,80)),('The Forest Friends',42,(255,255,255)),None,
 ('Made with love for',34,(255,210,80)),('Joseph',50,(255,255,255)),None,None,('Emma and Bailey',40,(255,255,255)),('doglovers.space',34,(255,210,80))]
H=1280+sum((l[1]*1.35 if l else 70) for l in lines)+700
im=Image.new('RGBA',(720,int(H)),(0,0,0,0)); d=ImageDraw.Draw(im); y=1280
for l in lines:
    if l is None: y+=70; continue
    y=ctext(d,y,l[0],l[1],l[2])+l[1]*0.1
im.save('roll.png'); print(im.size)
