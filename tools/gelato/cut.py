import sys
from rembg import remove, new_session
from PIL import Image
src, out, model = sys.argv[1], sys.argv[2], sys.argv[3]
im = Image.open(src).convert("RGB")
res = remove(im, session=new_session(model), alpha_matting=True, alpha_matting_foreground_threshold=245, alpha_matting_background_threshold=12, alpha_matting_erode_size=6)
res.save(out)
# preview on a dark background to check edges
bg = Image.new("RGBA", res.size, (40, 60, 120, 255)); bg.alpha_composite(res); bg.convert("RGB").save(out.replace(".png", "-check.jpg"), quality=90)
print(res.size, res.getbbox())
