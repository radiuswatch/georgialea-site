from PIL import Image, ImageDraw, ImageFont, ImageFilter
NAVY=(31,42,92,255); WHITE=(255,255,255,255)
FONT="fonts/LuckiestGuy.ttf"
art=Image.open("art/eb-3x.png").convert("RGBA")

def outlined(im, px):
    """character art with a white sticker outline px wide"""
    pad=px+4; base=Image.new("RGBA",(im.width+2*pad,im.height+2*pad)); base.paste(im,(pad,pad),im)
    a=base.split()[3].point(lambda v:255 if v>40 else 0).filter(ImageFilter.MaxFilter(2*(px//2)+1))
    a=a.filter(ImageFilter.GaussianBlur(1.5))
    out=Image.new("RGBA",base.size,WHITE); out.putalpha(a); out.alpha_composite(base); return out

def fit(im,h):
    return im.resize((round(im.width*h/im.height),h),Image.LANCZOS)

def text(canvas, s, cx, cy, size, fill=WHITE, stroke=NAVY, sw=None, maxw=None):
    d=ImageDraw.Draw(canvas)
    while True:
        f=ImageFont.truetype(FONT,size); sw2=sw or max(4,size//9)
        b=d.textbbox((0,0),s,font=f,stroke_width=sw2)
        if not maxw or b[2]-b[0]<=maxw: break
        size=int(size*0.95)
    d.text((cx,cy),s,font=f,fill=fill,stroke_width=sw2,stroke_fill=stroke,anchor="mm")

def grad(w,h,top,bot):
    g=Image.new("RGBA",(w,h)); d=ImageDraw.Draw(g)
    for y in range(h):
        t=y/(h-1); d.line([(0,y),(w,y)],fill=tuple(round(top[i]+(bot[i]-top[i])*t) for i in range(3))+(255,))
    return g

def place(canvas, im, cx, top):
    canvas.alpha_composite(im,(round(cx-im.width/2),round(top)))

# 1 kids tee front: transparent 3600x4500 (12x15 in @300dpi)
c=Image.new("RGBA",(3600,4500))
text(c,"Emma and Bailey",1800,330,430,maxw=3400)
place(c,outlined(fit(art,3300),40),1800,620)
text(c,"Color the Way!",1800,4220,380,maxw=3200)
c.save("print/1-kids-tee-front.png")

# 2 mug 11 oz full wrap: 2700x1125 (9 x 3.75 in), white
c=Image.new("RGBA",(2700,1125),WHITE)
ch=outlined(fit(art,960),14)
place(c,ch,700,80)
text(c,"Emma",1950,330,230); text(c,"and",1950,560,150); text(c,"Bailey",1950,790,230)
c.convert("RGB").save("print/2-mug-11oz-wrap.png",dpi=(300,300))

# 3 poster 12x16 + 0.125in bleed: 3675x4875 (keep text 0.5in inside)
c=grad(3675,4875,(255,228,140),(170,220,150))
d=ImageDraw.Draw(c)
import random; random.seed(7)
for i in range(70):   # soft confetti dots in crayon colors
    x,y,r=random.randint(0,3675),random.randint(0,4875),random.randint(18,46)
    col=random.choice([(230,57,70),(29,120,232),(255,183,3),(46,196,182),(155,93,229)])
    d.ellipse((x-r,y-r,x+r,y+r),fill=col+(150,))
text(c,"Grab Your Crayons!",1837,450,400,maxw=3300)
place(c,outlined(fit(art,3500),36),1837,800)
text(c,"Emma and Bailey",1837,4500,330,maxw=3100)
c.convert("RGB").save("print/3-poster-12x16.png",dpi=(300,300))

# 4 tote: transparent 3600x4200 (12x14 in)
c=Image.new("RGBA",(3600,4200))
text(c,"Emma and Bailey",1800,320,400,maxw=3400)
place(c,outlined(fit(art,3050),40),1800,600)
text(c,"Color the Way!",1800,3950,350,maxw=3200)
c.save("print/4-tote-front.png")

# 5 canvas 8x8 slim (32 mm sides): 3240x3240 (10.8 in), front face = centre 2400x2400
c=grad(3240,3240,(190,225,255),(255,235,170))
place(c,outlined(fit(art,1900),20),1620,420+260)
text(c,"Emma and Bailey",1620,560,210,maxw=2200)
c.convert("RGB").save("print/5-canvas-8x8-wrap.png",dpi=(300,300))

# proof sheet
ims=[Image.open(f"print/{n}") for n in ["1-kids-tee-front.png","2-mug-11oz-wrap.png","3-poster-12x16.png","4-tote-front.png","5-canvas-8x8-wrap.png"]]
th=[]
for im in ims:
    bg=Image.new("RGBA",im.size,(200,200,200,255)); bg.alpha_composite(im.convert("RGBA")); im=bg
    im.thumbnail((700,700)); th.append(im)
sheet=Image.new("RGB",(sum(t.width for t in th)+60*6,820),(255,255,255)); x=60
for t in th: sheet.paste(t,(x,60)); x+=t.width+60
sheet.save("print/proof.jpg",quality=88); print("ok", [i.size for i in ims])
