import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FM='/tmp/claude-0/s/845978482072/scratchpad/fonts/Montserrat.ttf'
def F(s,w='ExtraBold'):
    f=ImageFont.truetype(FM,s); f.set_variation_by_name(w); return f
W,H=1800,2700
BOOKS={
 'simply':   dict(title=['AI','Explained','Simply'], sub='A Plain-Words Guide for Everyone', ink=(28,78,90), acc=(214,110,70), shadow=None, yoff=330),
 'beginners':dict(title=['AI for','Beginners'], sub='Your Step-by-Step Start with AI Tools', ink=(255,255,255), acc=(255,176,59), shadow=(14,40,90), yoff=250),
 'pros':     dict(title=['AI for','Pros'], sub='Agents, Automation and Quality at Scale', ink=(255,255,255), acc=(240,196,92), shadow=(8,10,40), yoff=360),
}
def center(d,y,t,f,fill,**k): d.text(((W-d.textlength(t,font=f))/2,y),t,font=f,fill=fill,**k)
for slug,b in BOOKS.items():
    im=Image.open(f'art/{slug}.jpg').convert('RGB'); s=W/im.width
    im=im.resize((W,round(im.height*s)),Image.LANCZOS); y0=min(b['yoff'],im.height-H); im=im.crop((0,y0,W,y0+H))
    d=ImageDraw.Draw(im)
    def txt(y,t,f,fill):
        if b['shadow']:
            sh=Image.new('RGBA',im.size,(0,0,0,0)); ImageDraw.Draw(sh).text(((W-d.textlength(t,font=f))/2,y+6),t,font=f,fill=b['shadow']+(170,))
            im.paste(sh.filter(ImageFilter.GaussianBlur(10)),(0,0),sh.filter(ImageFilter.GaussianBlur(10)))
        center(ImageDraw.Draw(im),y,t,f,fill)
    txt(130,'THE SPARK STUDIOS AI LIBRARY',F(48,'Bold'),b['acc'])
    y=240
    for line in b['title']:
        f=F(250)
        while d.textlength(line,font=f)>W-200: f=F(f.size-8)
        txt(y,line,f,b['ink']); y+=f.size+10
    d=ImageDraw.Draw(im); d.line((W/2-160,y+30,W/2+160,y+30),fill=b['acc'],width=8)
    txt(y+70,b['sub'],F(64,'SemiBold'),b['ink'])
    # author band at the bottom
    band=Image.new('RGBA',(W,190),(0,0,0,120)); im.paste(band,(0,H-190),band)
    center(ImageDraw.Draw(im),H-150,'JOSEPH TOWNSEL',F(84,'ExtraBold'),(255,255,255))
    im.save(f'cover-{slug}.jpg',quality=92)
sheet=Image.new('RGB',(3*600+40,900),'white')
for i,slug in enumerate(BOOKS): sheet.paste(Image.open(f'cover-{slug}.jpg').resize((600,900)),(i*620,0))
sheet.save('covers-sheet.jpg',quality=90)
