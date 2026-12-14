from PIL import Image, ImageDraw
d2i=lambda x,y:(int(x*4/3),int(300+y*4/3))
EMMA=(150,100,68); MARY=(226,176,135); JOS=(200,145,100); BABY=(240,203,168); CREAM=(250,238,215); EAR=(214,170,125)
PTS=[((230,470),EMMA),((175,490),EMMA),((270,555),EMMA),((255,545),EMMA),
     ((400,320),MARY),((385,420),MARY),((400,400),MARY),
     ((520,230),JOS),((600,370),JOS),((590,350),JOS),
     ((490,490),BABY),
     ((610,590),CREAM),((620,720),CREAM),((640,600),CREAM),((570,620),EAR),((660,620),EAR)]
for k in ('L0','L1','L2','L3'):
    im=Image.open(f'ac/{k}.png').convert('RGB')
    for (x,y),col in PTS:
        p=d2i(x,y); c=im.getpixel(p)
        if k=='L3': print(k,(x,y),p,c)
        if c!=(255,255,255) and sum(c)>60: ImageDraw.floodfill(im,p,col,thresh=40)
    im.save(f'ac/{k}.png')
