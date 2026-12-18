import cv2
from PIL import Image, ImageDraw, ImageFont
sr = cv2.dnn_superres.DnnSuperResImpl_create(); sr.readModel("models/EDSR_x3.pb"); sr.setModel("edsr", 3)
up = sr.upsample(cv2.imread("ap/dl/appplanetusa-logo.png"))           # 1536x1536
icon = Image.fromarray(cv2.cvtColor(up, cv2.COLOR_BGR2RGB)).resize((1024, 1024), Image.LANCZOS)
icon.save("ap/out/app-planet-icon-1024.png")
icon.resize((512, 512), Image.LANCZOS).save("ap/out/app-planet-favicon-512.png")
AX = [600, 100]  # Fredoka axes: weight, width
# header logo: icon + name on the same dark background, 2400x800
bg = icon.getpixel((20, 1000)); W, H = 2400, 800
logo = Image.new("RGB", (W, H), bg)
ic = icon.resize((800, 800), Image.LANCZOS).convert("RGBA")
m = Image.new("L", (800, 800), 0); ImageDraw.Draw(m).ellipse((40, 40, 760, 760), fill=255)
from PIL import ImageFilter; m = m.filter(ImageFilter.GaussianBlur(70)); ic.putalpha(m)
base = logo.convert("RGBA"); base.alpha_composite(ic, (40, 0)); logo = base.convert("RGB")
d = ImageDraw.Draw(logo)
f = ImageFont.truetype("fonts/Fredoka.ttf", 210); f.set_variation_by_axes(AX)
d.text((870, 420), "App Planet", font=f, fill=(255, 255, 255), anchor="lb")
f2 = ImageFont.truetype("fonts/Fredoka.ttf", 140); f2.set_variation_by_axes(AX)
d.text((878, 600), "USA", font=f2, fill=(70, 205, 120), anchor="lb")
logo.save("ap/out/app-planet-logo-2400x800.png"); print("ok", bg)
