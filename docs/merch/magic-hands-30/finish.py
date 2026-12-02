# python3 finish.py N  -> magic-hands-30-party-NN.png (4320x5400, 300 DPI, feathered transparent edges) + pv-NN.jpg
import sys,numpy as np
from PIL import Image,ImageFilter,ImageDraw
i=int(sys.argv[1]);W,H=4320,5400
sl=Image.open('slogan.png').convert('RGBA')
im=Image.open('raw-%02d.png'%i).convert('RGB').resize((W,H),Image.LANCZOS).filter(ImageFilter.UnsharpMask(2,60,2)).convert('RGBA')
y0=H-1150;a=np.zeros((H,),np.float32);a[y0:]=np.clip(np.arange(H-y0)/500,0,1)*.85
scr=Image.new('RGBA',(W,H),(5,8,20,0));scr.putalpha(Image.fromarray((np.tile(a[:,None],(1,W))*255).astype('uint8')));im.alpha_composite(scr)
im.alpha_composite(sl,(0,H-900-130))
m=Image.new('L',(W,H),0);ImageDraw.Draw(m).rounded_rectangle((110,110,W-110,H-110),radius=260,fill=255);im.putalpha(m.filter(ImageFilter.GaussianBlur(70)))
im.save('magic-hands-30-party-%02d.png'%i,dpi=(300,300),compress_level=6)
pv=Image.new('RGBA',(W+800,H+900),(18,18,22,255));pv.alpha_composite(im,(400,450));pv.convert('RGB').resize(((W+800)//6,(H+900)//6)).save('pv-%02d.jpg'%i,quality=85)
