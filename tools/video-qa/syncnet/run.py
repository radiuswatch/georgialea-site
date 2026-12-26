"""SyncNet lip sync reading for one talking video: crops the speaking face, prints "offset FRAMES confidence C".
offset is in 25 fps frames (1 frame = 0.04 s); positive = the voice comes before the mouth. Model: Joon Son Chung's SyncNet
(MIT, see LICENSE.md), weights from the authors' Oxford site, downloaded by setup.sh into data/ (not committed).
Joseph, 2026-12-26: "I want the best most accurate one". Tested: in-sync Maya/Darius -1..0, the shifted versions +8/+9.
  python3 run.py VIDEO
"""
import os, sys, tempfile, subprocess, logging, types
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
logging.disable(logging.CRITICAL)


def crop(v, out):
    argv, sys.argv = sys.argv, ['x']; import qa; sys.argv = argv
    w, h = [int(x) for x in subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=width,height',
                                            '-of', 'csv=p=0', v], capture_output=True, text=True).stdout.strip().split(',')[:2]]
    sw = 480; sh = int(h * sw / w) // 2 * 2
    tr = qa.face_track(qa.frames(v, sw, sh, 25))
    bx = np.array([b[:4] for b in tr if b])
    if len(bx) < 25: raise SystemExit('no face found')
    x, y, bw, bh = np.median(bx, 0); s = max(bw, bh) * 1.4; k = w / sw
    X, Y, S = int((x + bw / 2 - s / 2) * k), int((y + bh / 2 - s / 2) * k), int(s * k)
    X, Y = max(0, X), max(0, Y); S = min(S, w - X, h - Y)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', v, '-vf', f'crop={S}:{S}:{X}:{Y},scale=224:224,fps=25', '-ac', '1', '-ar', '16000',
                    '-c:v', 'libx264', '-crf', '16', out], check=True)


if __name__ == '__main__':
    from SyncNetInstance import SyncNetInstance
    tmp = tempfile.mkdtemp(); c = os.path.join(tmp, 'face.mp4'); crop(sys.argv[1], c)
    s = SyncNetInstance(); s.loadParameters(os.path.join(HERE, 'data', 'syncnet_v2.model'))
    opt = types.SimpleNamespace(batch_size=20, vshift=15, tmp_dir=tmp, reference='r')
    off, conf, _ = s.evaluate(opt, videofile=c)
    print(f'offset {int(off)} confidence {float(conf):.2f}')
