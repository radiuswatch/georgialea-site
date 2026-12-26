# Video checks (run on every finished video before anyone sees it)

Joseph, 2026-12-24: "Make sure we are using every safeguard that we have to check each finished product for any errors like
movement and the big one lip sync." Rule 11 in CLAUDE.md.

| Tool | Use it for |
|---|---|
| `qa.py` | **Every finished video.** Basics, loudness, hidden vendor labels, spoken words vs script, lip sync, movement. |
| `lipsync_check.py` | Older mouth sheet with a hand-picked mouth point (qa.py now finds the mouth itself and writes lipsync.jpg). |
| `docs/emma-bailey/tools/xsync.py` | Edits that join several talking clips under music: proves each clip stayed in sync inside the final edit. |
| `docs/emma-bailey/tools/synccheck.py` | Same idea using first spoken words (when there is no music). |

    python3 -I tools/video-qa/qa.py VIDEO                                   # any video
    python3 -I tools/video-qa/qa.py VIDEO --talking --script "exact words"  # someone speaks on screen
    python3 -I tools/video-qa/qa.py CLIP --expect-motion                    # tour clips, b-roll: must keep moving

The last line is `QA PASS` or `QA FAIL`. A FAIL is remade or left out, never posted or delivered. WARN lines are for you to look
at: planned cuts and end cards show up as "jumps", and one short silent-mouth stretch is often the mouth getting ready for the
next word. Always also look at `<video>-qa/stills.jpg` (warped hands, faces, rooms, misspelled text) and, for talking clips,
`lipsync.jpg` (mouth every 0.2 s, voice level under it: open on tall bars, closed on empty ones).

What the lip-sync part does: finds the face in every frame (`models/yunet.onnx`, OpenCV Zoo YuNet, MIT licence), measures how much
the lips move between the mouth corners, and lines that up with the voice. Limits: the voice may come at most 0.1 s before the
mouth moves, or 0.2 s after (a real mouth leads its sound slightly); the match must be at least 0.15 (0.3 to pass clean).

Tested 2026-12-24: a good Maya clip passes (mouth 0.08 s ahead, match 0.69); the same clip with the voice moved 0.3 s late or
early FAILS; the garbled Maya ad 6 clip FAILS (words changed); the 7 posted Maya ads pass. The label check passes finished tours
and catches the vendor name inside a raw studio clip.

## Three more checks (Joseph, 2026-12-25: "Build these three checks")
- **Right face** (`--talking`): every face is followed; human-looking faces (finder confidence about 0.9) are preferred
  over a cartoon dog or snowman (0.5-0.83), and the one whose mouth follows the voice is judged. A face visible in under
  60% of frames (half off the edge) turns a sync FAIL into a WARN: judge it by eye. No more hand cropping.
- **Story** (`--expect "what the shot must show"`): 9 frames -> vision model (default anthropic/claude-sonnet-5.6 via
  OpenRouter, about half a cent; QA_VISION_MODEL to change; the proxy injects the key). Checks props present/absent,
  direction of travel, same look in every frame, warped bodies. Write the description from the shot list and say what
  must NOT be there ("the puppy wears NO scarf"). Gemini Flash was tested and was too jumpy (failed good shots).
- **Cut sound** (automatic on any video with cuts and sound): flags a jump of 10 dB or more right on a cut.
Tested on the Snowman's Scarf: caught the old running shot (toward the camera), a scarf that should be gone, the v2
window sound jump (+17 dB), and passed the fixed shots and v3. It also found a morph in shot 7 (Bailey's face and fur
change for a moment at the sneeze) that a frame-by-frame look had missed.

## Cast check: the right people in every drama shot (Joseph, 2026-12-25: "Build the cast check into Mini Dramas")
People swapped out of scenes is one of the biggest problems with AI video (our Shoeshine Boy shots 19 to 21 showed a
light-skinned stranger, and then a different young man, in place of Eli). `castcheck.py` checks every shot of a drama:

    python3 -I tools/video-qa/castcheck.py shots/c*.mp4 --cast cast.json --plan plan.json --json report.json

- `cast.json`: each character's saved Brand Vault portrait (`ref`), a short description (`look`) and SIGNATURE features
  (`must`: a hairstyle or signature outfit piece that never changes). Example: docs/spark-studio/minidrama/shoeshine/.
- `plan.json`: who is in each shot (`cast`), whose face is visible (`faces`), and `extras: true` for crowd shots.
  Fill `faces` from the approved start picture, or from a good take (the report's `seen` list).
- Faces: every face is matched to the saved portraits. FAIL if a face matches a cast member who isn't in the shot, or
  if someone in `faces` never shows a face that matches them (a look-alike replaced them). Measured on the Shoeshine
  Boy: the right person scores 0.39 to 0.85, strangers 0.25 or less.
- Look: a vision model compares 12 frames with the portraits, including people seen from behind (skin tone, hair, age,
  build, signature features). Other clothes changes are notes only.
- A FAIL means the shot is remade before anyone sees it. The studio tool will do that once automatically, for free.
- Costs about 1 to 2 cents per shot (OpenRouter key). The face model (38 MB) downloads on first use.

## Known mistakes (2026-12-26)
Every picture check also looks for each mistake listed in `known-mistakes.md` (Joseph: "make sure that the checker tool has
all the knowledge of the mistakes that we run into"). New options: `--look` (picture check without a description),
`--ref "Name=picture"` (the character or product the video must match; catches strangers and look-alikes), `--shape
tall|wide|square`. The problem desk passes all of these for customer videos. Add a line to known-mistakes.md whenever a
new kind of mistake slips through.

## SyncNet: the most accurate lip sync judge (2026-12-26)
Joseph: "I want the best most accurate one". `--talking` now also runs SyncNet (Joon Son Chung, Oxford VGG; MIT licence),
a model trained to measure lip sync. It reads the offset in 25 fps frames: within ±1 frame (0.04 s) PASS, 2 WARN, 3 or more
FAIL (weak confidence under 1.5 is only a WARN; then the eyes decide). Tested: the in-sync Maya and Darius ads read -1..0,
the versions with the sound moved 0.32/0.36 s read +8/+9. One-time setup in a new session (about 250 MB):
`sh tools/video-qa/syncnet/setup.sh`. Without it the check prints "not installed" and you judge by eye.
