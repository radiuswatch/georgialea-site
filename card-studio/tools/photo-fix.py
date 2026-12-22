#!/usr/bin/env python3
"""Photo helpers for the Card Designer (kit tool, 2026-11-24). Free, offline, no API.

  python3 photo-fix.py check   <image> <display width px> [--dpr 2]
      Says whether the photo is sharp enough for that on-screen width (phones show 2 pixels per CSS px).
  python3 photo-fix.py upscale <in> <out> [--x 2|4]
      AI upscale (FSRCNN) + light sharpen. Use for a small photo that must be shown bigger.
  python3 photo-fix.py cutout  <in> <out.png>
      Removes the background (u2netp) and writes a transparent PNG (headshot on a brand color, logo on a plate).

Models live next to this kit in models/ (FSRCNN_x2.pb, FSRCNN_x4.pb, u2netp.onnx).
"""
import argparse, os, sys

KIT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELS = os.path.join(KIT, "models")


def check(a):
    from PIL import Image
    w, h = Image.open(a.image).size
    need = int(a.width * a.dpr)
    ratio = w / need
    verdict = "SHARP" if ratio >= 0.9 else ("OK after upscale --x 2" if ratio >= 0.45 else "TOO SMALL: do not use full-width; use it small, or blur/darken it as a backdrop")
    print(f"{a.image}: {w}x{h}px, needs ~{need}px wide for {a.width}px at {a.dpr}x -> {ratio:.2f} -> {verdict}")


def upscale(a):
    import cv2
    sr = cv2.dnn_superres.DnnSuperResImpl_create()
    sr.readModel(os.path.join(MODELS, f"FSRCNN_x{a.x}.pb"))
    sr.setModel("fsrcnn", a.x)
    im = cv2.imread(a.inp, cv2.IMREAD_COLOR)
    if im is None:
        sys.exit(f"cannot read {a.inp}")
    out = sr.upsample(im)
    blur = cv2.GaussianBlur(out, (0, 0), 1.2)
    out = cv2.addWeighted(out, 1.35, blur, -0.35, 0)    # gentle unsharp mask
    cv2.imwrite(a.out, out, [cv2.IMWRITE_JPEG_QUALITY, 92])
    print(f"{a.inp} {im.shape[1]}x{im.shape[0]} -> {a.out} {out.shape[1]}x{out.shape[0]}")


def cutout(a):
    os.environ.setdefault("U2NET_HOME", MODELS)
    from rembg import remove, new_session
    from PIL import Image
    img = remove(Image.open(a.inp), session=new_session("u2netp"))
    img.save(a.out)
    print(f"{a.inp} -> {a.out} (transparent PNG {img.size[0]}x{img.size[1]})")


def main():
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="cmd", required=True)
    c = sp.add_parser("check"); c.add_argument("image"); c.add_argument("width", type=int); c.add_argument("--dpr", type=float, default=2)
    u = sp.add_parser("upscale"); u.add_argument("inp"); u.add_argument("out"); u.add_argument("--x", type=int, choices=(2, 4), default=2)
    k = sp.add_parser("cutout"); k.add_argument("inp"); k.add_argument("out")
    a = ap.parse_args()
    {"check": check, "upscale": upscale, "cutout": cutout}[a.cmd](a)


if __name__ == "__main__":
    main()
