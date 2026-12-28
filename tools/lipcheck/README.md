# Lip-sync check (Mini Dramas)

`lipcheck.py VIDEO [face_landmarker.task]` prints JSON: `verdict` pass / fail / skip, plus `corr` (how well the lip gap follows
the voice, best within +-0.24 s), `move_speech` (how much the mouth moves while the voice speaks) and `why` on a fail.
It finds faces in zoomed-in squares of the frame (MediaPipe's finder only sees close faces), follows each face, reads the inner-lip
gap every frame and keeps the face that follows the voice best. Fail: `corr < 0.25` or `move_speech < 0.02`, or no visible mouth.

Calibrated 2026-12-28 on the Midnight Tenant re-test: shots 1-7 pass (corr 0.31-0.60), shot 8 fails (mouth open in silence,
corr 0.17), shot 9 fails (mouth barely moves, 0.006). Both fails were confirmed by eye.

## On the host (runs from studio/drama.php, `st_drama_lip_check`)
Folder `/home1/thrypjmy/lipcheck` (outside public_html): `lipcheck.py`, `face_landmarker.task`
(storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task),
`py/` = `pip3 install --target py mediapipe 'numpy<2' opencv-python-headless` (Python 3.9 on the host),
`lib/libGLESv2.so.2` (the host lacks it; copied from Debian libgles2, needs only GLIBC 2.14). Run with
`LD_LIBRARY_PATH=lib PYTHONPATH=py FFMPEG=... FFPROBE=... python3 lipcheck.py VIDEO`. About 5-7 s per 5 s shot.
Switch off with `ST_DRAMA_LIPCHECK = false` in drama.php.
