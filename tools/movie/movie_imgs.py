import random, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
out = sys.argv[1]
art = Image.open("art/eb-3x.png").convert("RGBA")
NAVY = (31, 42, 92)
def outline(im, px):
    pad = px + 4; b = Image.new("RGBA", (im.width+2*pad, im.height+2*pad)); b.paste(im, (pad, pad), im)
    a = b.split()[3].point(lambda v: 255 if v > 40 else 0).filter(ImageFilter.MaxFilter(2*(px//2)+1)).filter(ImageFilter.GaussianBlur(1.5))
    o = Image.new("RGBA", b.size, (255, 255, 255, 255)); o.putalpha(a); o.alpha_composite(b); return o
def fit_h(im, h): return im.resize((round(im.width*h/im.height), h), Image.LANCZOS)
def grad(w, h, top, bot):
    g = Image.new("RGBA", (w, h)); d = ImageDraw.Draw(g)
    for y in range(h):
        t = y/(h-1); d.line([(0, y), (w, y)], fill=tuple(round(top[i]+(bot[i]-top[i])*t) for i in range(3))+(255,))
    return g
def title(im, lines, y0, size):
    d = ImageDraw.Draw(im); f = ImageFont.truetype("fonts/LuckiestGuy.ttf", size)
    for i, s in enumerate(lines):
        d.text((im.width//2, y0+i*int(size*1.05)), s, font=f, fill="white", stroke_width=size//9, stroke_fill=NAVY, anchor="mm")
W, H = 900, 1200
themes = {
  "adv-berry-woods.jpg": ((120, 200, 255), (60, 140, 70), ["THE BERRY WOODS", "ADVENTURE"], [(230, 57, 70), (155, 93, 229), (90, 60, 160)]),
  "adv-christmas.jpg": ((20, 30, 80), (60, 90, 160), ["CHRISTMAS IN", "BERRY WOODS"], [(255, 255, 255)]),
  "adv-birthday.jpg": ((255, 200, 220), (255, 160, 120), ["BAILEY'S BIG", "BIRTHDAY PARTY"], [(29, 120, 232), (255, 183, 3), (46, 196, 182), (230, 57, 70)]),
}
random.seed(3)
for fn, (top, bot, lines, dots) in themes.items():
    c = grad(W, H, top, bot); d = ImageDraw.Draw(c)
    for _ in range(90 if "christmas" in fn else 45):
        x, y, r = random.randint(0, W), random.randint(0, H), random.randint(6, 18) if "christmas" in fn else random.randint(10, 26)
        d.ellipse((x-r, y-r, x+r, y+r), fill=random.choice(dots)+(200 if "christmas" in fn else 170,))
    ch = outline(fit_h(art, 900), 14); c.alpha_composite(ch, ((W-ch.width)//2, H-ch.height+30))
    title(c, lines, 120, 92)
    c.convert("RGB").save(f"{out}/{fn}", quality=86)
icon = Image.open("eb/emma-and-bailey-icon-1024.png").convert("RGB")
icon.resize((512, 512), Image.LANCZOS).save(f"{out}/icon-512.png")
fit_h(art, 700).save(f"{out}/hero.png", optimize=True)
og = grad(1200, 630, NAVY, (59, 47, 143)); og.alpha_composite(outline(fit_h(art, 600), 10), (60, 20))
title(og, ["YOUR CHILD,", "STARRING IN AN", "EMMA AND BAILEY", "MOVIE"], 170, 78)
og = og.convert("RGB"); og2 = Image.new("RGB", (1200, 630)); og2.paste(og)
og2.save(f"{out}/og.jpg", quality=86)
print("ok")
