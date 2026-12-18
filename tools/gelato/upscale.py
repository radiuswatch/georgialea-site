import cv2, numpy as np, sys, time
from PIL import Image
src, cut, out = sys.argv[1:4]
rgb = cv2.imread(src)                      # original on white
a = np.array(Image.open(cut))[:, :, 3]     # alpha from the cut-out
sr = cv2.dnn_superres.DnnSuperResImpl_create(); sr.readModel("models/EDSR_x3.pb"); sr.setModel("edsr", 3)
t=time.time(); up = sr.upsample(rgb); print("sr", up.shape, round(time.time()-t), "s")
a3 = cv2.resize(a, (up.shape[1], up.shape[0]), interpolation=cv2.INTER_CUBIC)
rgba = cv2.cvtColor(up, cv2.COLOR_BGR2RGBA); rgba[:, :, 3] = a3
im = Image.fromarray(rgba); im = im.crop(im.getbbox()); im.save(out); print(im.size)
