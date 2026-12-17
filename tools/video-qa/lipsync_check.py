#!/usr/bin/env python3
"""Lip-sync check sheet for talking clips (standing rule, Joseph 2026-12-14/17: "double check the mouth syncing").

Makes a contact sheet: the mouth every STEP seconds (tracked frame to frame), with a bar under each tile showing how
loud the voice is at that moment. In sync = mouth open on tall bars, closed on empty bars, and words starting with
the bars (not before or after). Read it by eye; automatic scores were fooled by beards and teeth, so none is given.

  python3 lipsync_check.py clip.mp4 --mouth X,Y --out sheet.jpg [--step 0.2] [--from 0] [--to END]

X,Y = mouth centre in the clip's own pixels on the first frame (look at one frame to find it).
Needs only ffmpeg, numpy and Pillow.
"""
import argparse, json, subprocess
import numpy as np
from PIL import Image, ImageDraw


def probe(path):
    s = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
                                   'stream=width,height,r_frame_rate', '-of', 'json', path],
                                  capture_output=True, text=True).stdout)['streams'][0]
    a, b = s['r_frame_rate'].split('/')
    return int(s['width']), int(s['height']), float(a) / float(b)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('clip'); ap.add_argument('--mouth', required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--step', type=float, default=0.2); ap.add_argument('--from', dest='t0', type=float, default=0)
    ap.add_argument('--to', dest='t1', type=float, default=1e9)
    o = ap.parse_args()
    w, h, fps = probe(o.clip)
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', o.clip, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    n = len(raw) // (w * h * 3)
    fr = np.frombuffer(raw[:n * w * h * 3], np.uint8).reshape(n, h, w, 3)
    sr = 16000
    a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', o.clip, '-vn', '-ac', '1', '-ar', str(sr), '-f', 's16le', '-'],
                                     capture_output=True).stdout, np.int16).astype(np.float32)
    bw, bh = int(w * 0.2), int(w * 0.14)
    cx, cy = map(int, o.mouth.split(','))
    g = fr.mean(axis=3)
    pos = [(cx, cy)]; tpl = g[0, cy - bh // 2:cy + bh // 2, cx - bw // 2:cx + bw // 2]
    for i in range(1, n):  # simple block-matching tracker
        px, py = pos[-1]; best = None; bp = (px, py)
        for dy in range(-12, 13, 2):
            for dx in range(-12, 13, 2):
                x, y = px + dx, py + dy
                if x - bw // 2 < 0 or y - bh // 2 < 0 or x + bw // 2 > w or y + bh // 2 > h: continue
                d = np.mean(np.abs(g[i, y - bh // 2:y + bh // 2, x - bw // 2:x + bw // 2] - tpl))
                if best is None or d < best: best, bp = d, (x, y)
        pos.append(bp); x, y = bp
        tpl = 0.85 * tpl + 0.15 * g[i, y - bh // 2:y + bh // 2, x - bw // 2:x + bw // 2]
    ts = np.arange(max(0, o.t0), min(n / fps, o.t1), o.step)
    win = int(sr * 0.06)
    rms = [float(np.sqrt(np.mean(a[max(0, int(t * sr) - win // 2):int(t * sr) + win // 2] ** 2) + 1e-9)) for t in ts]
    top = max(rms) or 1
    tw, th = 150, int(150 * bh / bw)
    cols = 10; rows = (len(ts) + cols - 1) // cols
    sh = Image.new('RGB', (cols * (tw + 4), rows * (th + 34)), 'white'); d = ImageDraw.Draw(sh)
    for k, t in enumerate(ts):
        i = min(n - 1, int(round(t * fps))); x, y = pos[i]
        tile = Image.fromarray(fr[i, y - bh // 2:y + bh // 2, x - bw // 2:x + bw // 2]).resize((tw, th))
        X, Y = (k % cols) * (tw + 4), (k // cols) * (th + 34)
        sh.paste(tile, (X, Y))
        lv = rms[k] / top
        d.rectangle((X, Y + th + 4, X + int(tw * lv), Y + th + 14), fill=(200, 60, 40) if lv > 0.15 else (190, 190, 190))
        d.text((X + 2, Y + th + 17), f'{t:.1f}s', fill='black')
    sh.save(o.out, quality=88)
    print(o.out, f'{len(ts)} tiles, {fps:g} fps, {n} frames')


if __name__ == '__main__':
    main()
