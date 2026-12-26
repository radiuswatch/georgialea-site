"""App Planet USA social pictures (Joseph, 2026-12-26: "I need background for Facebook app planet").
Dark space background with green glows and the App Planet planet logo (appplanetusa.com/assets/appplanetusa-logo.png).

Usage: python3 make_covers.py OUTDIR
Writes appplanet-facebook-cover.jpg (1640x624: words kept in the middle band, which phones show; the profile picture
covers the bottom-left on computers). No prices and no email address (CLAUDE.md rules 8 and 13)."""
import os, sys
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'spark-studio', 'social'))
import make_social as ms

GREEN, MINT, DEEP = (34, 197, 94), (134, 239, 172), (6, 78, 59)
HERE = os.path.dirname(os.path.abspath(__file__))

def logo(size):
    im = Image.open(os.path.join(HERE, 'appplanet-logo-512.png')).convert('RGBA').resize((size, size), Image.LANCZOS)
    m = Image.new('L', (size, size), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, size - 1, size - 1), int(size * 0.24), fill=255)
    im.putalpha(m); return im

def facebook_cover(path, w=1640, h=624):
    ms.BASE = (4, 10, 8)
    img = ms.glow_bg(w, h, [(0.12, 0.15, 0.45, DEEP, 0.9), (0.9, 0.7, 0.5, (16, 120, 80), 0.6), (0.5, 1.2, 0.35, GREEN, 0.35)])
    d = ImageDraw.Draw(img); cx = w // 2
    L = logo(92); img.paste(L, (cx - 250, 58), L)
    d.text((cx - 140, 104), 'App Planet USA', font=ms.font(ms.F_XB, 56), fill='white', anchor='lm')
    d.text((cx, 205), 'We build it for you', font=ms.font(ms.F_XB, 84), fill='white', anchor='ma')
    ms.grad_text(img, (cx, 308), 'Tours · Apps · AI Agents · Websites', ms.font(ms.F_XB, 52), c1=MINT, c2=GREEN, anchor='ma')
    d.text((cx, 404), 'Listing video tours, church and business websites, digital cards', font=ms.font(ms.F_SB, 29), fill=(203, 225, 213), anchor='ma')
    d.text((cx, 462), 'appplanetusa.com', font=ms.font(ms.F_B, 40), fill='white', anchor='ma')
    img.convert('RGB').save(path, quality=92)

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    os.makedirs(out, exist_ok=True)
    facebook_cover(os.path.join(out, 'appplanet-facebook-cover.jpg'))
