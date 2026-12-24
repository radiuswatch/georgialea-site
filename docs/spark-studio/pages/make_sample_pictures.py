# Builds the landing-page sample pictures (book author, cover maker, novel, picture book, brand vault) from real
# finished studio books (2026-12-21 test books) and the Cuddle Cub Ad Pack. Inputs were in the session scratchpad:
# books/ = cover/interior PDFs rendered with pdftoppm, ads/ = docs/spark-studio/ads/sample-pack-cuddle-cub/.
from PIL import Image, ImageDraw, ImageFilter, ImageFont
B='books/'; OUT='/home/user/georgialea-site/studio/img/'; F='/home/user/georgialea-site/studio/fonts/'
BG=(16,20,40)
def canvas(w=1080,h=1080):
    im=Image.new('RGB',(w,h),BG); d=ImageDraw.Draw(im)
    for y in range(h): d.line([(0,y),(w,y)],fill=(int(16+20*y/h),int(20+8*y/h),int(40+30*y/h)))
    return im
def fit(p,h=None,w=None):
    im=Image.open(p).convert('RGB')
    if h: return im.resize((int(im.width*h/im.height),h),Image.LANCZOS)
    return im.resize((w,int(im.height*w/im.width)),Image.LANCZOS)
def put(c,im,x,y,rot=0,border=0):
    if border: b=Image.new('RGB',(im.width+2*border,im.height+2*border),(255,255,255)); b.paste(im,(border,border)); im=b
    im=im.convert('RGBA')
    if rot: im=im.rotate(rot,expand=True,resample=Image.BICUBIC)
    sh=Image.new('RGBA',(im.width+60,im.height+60),(0,0,0,0)); m=im.split()[3]
    sh.paste((0,0,0,150),(30,40),m); sh=sh.filter(ImageFilter.GaussianBlur(16))
    c.paste(sh,(x-30,y-30),sh); c.paste(im,(x,y),im)
def save(c,n): c.save(OUT+n,quality=86); print(n,c.size)

# 1 book author: three real books
c=canvas(); p=fit(B+'hpc-front.jpg',h=300); n=fit(B+'novel-ebook-cover.jpg',h=510); k=fit(B+'hcc-front.jpg',h=390)
gap=(1080-p.width-n.width-k.width)//4
put(c,p,gap,(1080-p.height)//2+40,rot=3); put(c,n,2*gap+p.width,(1080-n.height)//2); put(c,k,3*gap+p.width+n.width,(1080-k.height)//2+20,rot=-3); save(c,'book-author-3.jpg')
# 2 cover maker: full paperback wrap + front
c=canvas(); w=fit(B+'hc-1.jpg',w=1000); put(c,w,40,(1080-w.height)//2+20)
d=ImageDraw.Draw(c); f=ImageFont.truetype(F+'LiberationSans-Bold.ttf',30)
d.text((40,(1080-w.height)//2-40),'Paperback cover: back, spine and front',font=f,fill=(230,232,245)); save(c,'cover-wrap.jpg')
# 3 novel writer: cover + 2 typeset pages
c=canvas(); put(c,fit(B+'hn-006.jpg',h=700),560,250,rot=-4,border=0); put(c,fit(B+'hn-005.jpg',h=700),330,190,rot=2); put(c,fit(B+'novel-ebook-cover.jpg',h=660),50,300,rot=4); save(c,'novel-pages.jpg')
# 4 picture book: cover + inside pages
c=canvas(); put(c,fit(B+'hp-05.jpg',h=460),560,560,rot=-3); put(c,fit(B+'hp-03.jpg',h=460),560,80,rot=3); put(c,fit(B+'hpc-front.jpg',h=640),40,220,rot=-2); save(c,'picture-book-pages.jpg')
# 5 brand vault: product photo + colors -> same product in every ad
c=canvas(); d=ImageDraw.Draw(c); fb=ImageFont.truetype(F+'LiberationSans-Bold.ttf',34); fr=ImageFont.truetype(F+'LiberationSans-Regular.ttf',26)
card=Image.new('RGB',(420,560),(250,250,252)); cd=ImageDraw.Draw(card)
cd.text((24,20),'Your Brand Vault',font=fb,fill=(20,24,48))
card.paste(fit(OUT+'product-blue.jpg',w=372),(24,74))
cd.text((24,460),'Product: Cuddle Cub',font=fr,fill=(60,64,90))
for i,col in enumerate([(0x1E,0x6F,0xD9),(0xFF,0xD2,0x3F)]): cd.rounded_rectangle((24+i*70,500,24+i*70+56,540),radius=10,fill=col)
cd.text((170,505),'Brand colors',font=fr,fill=(60,64,90))
put(c,card,40,300)
d.text((520,230),'Used in every ad',font=fb,fill=(235,236,250))
ads='ads/'
for i,a in enumerate(['ad01','ad06','ad07','ad10']):
    put(c,fit(ads+a+'.jpg',w=245),520+(i%2)*270,290+(i//2)*275)
d.text((470,535),'→',font=ImageFont.truetype(F+'LiberationSans-Bold.ttf',60),fill=(140,170,255))
save(c,'brand-vault-match.jpg')

# Brand Vault page picture (character row + product row), 2026-12-24
c=canvas(); d=ImageDraw.Draw(c); fb=ImageFont.truetype(F+'LiberationSans-Bold.ttf',36)
def sq(p,s=236,top=True):
    im=Image.open(p).convert('RGB'); w,h=im.size; m=min(w,h); im=im.crop(((w-m)//2,0 if top else (h-m)//2,(w-m)//2+m,m if top else (h-m)//2+m))
    return im.resize((s,s),Image.LANCZOS)
# picture-book pages have a text box at the bottom: crop the top 72% of the page
def scene(p,s=236):
    im=Image.open(p).convert('RGB'); w,h=im.size; im=im.crop((int(w*.1),0,int(w*.9),int(h*.74))); return im.resize((s,s),Image.LANCZOS)
d.text((40,180),'One saved character, every scene',font=fb,fill=(235,236,250))
for i,p in enumerate(['books/hp-03.jpg','books/hp-08.jpg','books/hp-10.jpg','books/hp-12.jpg']): put(c,scene(p),40+i*256,240)
d.text((40,560),'One saved product, every ad',font=fb,fill=(235,236,250))
for i,a in enumerate(['ad02','ad04','ad07','ad09']): put(c,sq('ads/'+a+'.jpg'),40+i*256,620)
c.save(OUT+'brand-vault-match.jpg',quality=86); print('ok')
