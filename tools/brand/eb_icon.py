from PIL import Image, ImageDraw, ImageFont, ImageFilter
art = Image.open("art/eb-3x.png").convert("RGBA")          # 1829x2972, offset = orig*3 - (558, 39)
def box(x0, y0, x1, y1): return (max(0, x0*3-558), max(0, y0*3-39), x1*3-558, y1*3-39)
emma = art.crop(box(195, 10, 600, 372))                    # head, shoulders, waving hand
bailey = art.crop(box(530, 598, 790, 840))                 # head and red collar
import numpy as np, cv2   # keep only Bailey: the largest connected shape (drops bits of Emma's hand and skirt)
_a = np.array(bailey); n, lab, st, _ = cv2.connectedComponentsWithStats((_a[:, :, 3] > 20).astype(np.uint8))
_k = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA])); _a[lab != _k, 3] = 0; bailey = Image.fromarray(_a)
def outline(im, px):
    pad = px + 4; b = Image.new("RGBA", (im.width+2*pad, im.height+2*pad)); b.paste(im, (pad, pad), im)
    a = b.split()[3].point(lambda v: 255 if v > 40 else 0).filter(ImageFilter.MaxFilter(2*(px//2)+1)).filter(ImageFilter.GaussianBlur(1.5))
    o = Image.new("RGBA", b.size, (255, 255, 255, 255)); o.putalpha(a); o.alpha_composite(b); return o
def fit_w(im, w): return im.resize((w, round(im.height*w/im.width)), Image.LANCZOS)
S = 1024
icon = Image.new("RGBA", (S, S))
d = ImageDraw.Draw(icon)
for r in range(S//2, 0, -1):                               # sunny radial background, crayon yellow
    t = r/(S/2); col = (round(255-20*t), round(214-40*t), round(90-40*t), 255)
    d.ellipse((S/2-r*1.45, S/2-r*1.45, S/2+r*1.45, S/2+r*1.45), fill=col)
e = outline(fit_w(emma, 1000), 12)
icon.alpha_composite(e, (-70, S - e.height + 40))
b = outline(fit_w(bailey, 470), 12)
icon.alpha_composite(b, (S - b.width + 10, S - b.height + 25))
icon = icon.crop((0, 0, S, S))
icon.convert("RGB").save("eb/emma-and-bailey-icon-1024.png")
icon.convert("RGB").resize((512, 512), Image.LANCZOS).save("eb/emma-and-bailey-favicon-512.png")
icon.convert("RGB").resize((48, 48), Image.LANCZOS).resize((192, 192), Image.NEAREST).save("eb/check-48.png")
# header logo: transparent, icon in a circle + name in party style
W, H = 2400, 800
logo = Image.new("RGBA", (W, H))
m = Image.new("L", (760, 760), 0); ImageDraw.Draw(m).ellipse((0, 0, 759, 759), fill=255)
ic = icon.resize((760, 760), Image.LANCZOS); ic.putalpha(m)
ring = Image.new("RGBA", (800, 800)); ImageDraw.Draw(ring).ellipse((0, 0, 799, 799), fill=(31, 42, 92, 255))
logo.alpha_composite(ring, (0, 0)); logo.alpha_composite(ic, (20, 20))
d = ImageDraw.Draw(logo); f = ImageFont.truetype("fonts/LuckiestGuy.ttf", 250)
d.text((870, 330), "Emma and", font=f, fill=(255, 255, 255), stroke_width=24, stroke_fill=(31, 42, 92), anchor="lm")
d.text((870, 590), "Bailey", font=f, fill=(255, 255, 255), stroke_width=24, stroke_fill=(31, 42, 92), anchor="lm")
logo = logo.crop(logo.getbbox()); logo.save("eb/emma-and-bailey-logo.png"); print(logo.size)
prev = Image.new("RGB", (1900, 700), (235, 235, 235)); prev.paste(icon.convert("RGB").resize((600, 600)), (20, 50))
lg = logo.copy(); lg.thumbnail((1000, 400)); prev.paste(lg, (660, 60), lg)
prev.paste(Image.open("eb/check-48.png"), (660, 480)); prev.save("eb/preview.jpg", quality=88)
