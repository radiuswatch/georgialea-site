# Known mistakes the checker looks for

Joseph, 2026-12-26: "Make sure that the checker tool has all the knowledge of the mistakes that we run into so it's looking
for these issues."

`qa.py` reads this file on every run. The lines under **What the picture check looks for** go word for word into the
vision check (story.jpg, 9 frames), for our own videos and for every video the problem desk checks for customers.
**When a new kind of mistake slips through, add one line here** (plain words, what a viewer would notice), with where we
saw it in brackets. The bracket part is for us; it is cut before the line goes to the checker.

## What the picture check looks for
- A person's eyes stay closed or half closed for a long stretch while they talk or look at the camera. (Maya ads, 2026-12-25)
- A stranger, an extra person or a look-alike appears instead of the character in the reference picture, or the face, skin tone, hair or age drifts away from the reference. (Shoeshine takes 19-21; Darius)
- The same character appears twice in one frame. (birthday video: two Baileys)
- A character's clothes change during the shot, or they wear something the description doesn't say (shirtless, wrong colors, a scarf that shouldn't be there). (Joseph's intro; the dog's scarf)
- Warped, melted or extra hands, fingers, arms, legs or faces; teeth or eyes that look wrong.
- A character who should be silent moves their mouth as if talking or singing, or two people talk at once. (dance clips copied lip movement from the motion reference)
- Someone walks or runs backwards, reverses direction, slides without stepping, or comes toward the camera when they should move away.
- A sudden odd action nobody asked for: a sneeze, a jerk, a twitch, a jump. (Bailey's sneeze in an early clip)
- Something morphs, pops in or vanishes in the middle of the picture between frames.
- The room or background changes during the shot: walls bend, objects melt, furniture moves or the place becomes a different place.
- An old or wrong prop from a reference shows up (an old grey boat instead of the new one), or a prop the description names is missing or held wrong. (Ep6 pond; the Magic Book and its box)
- Text in the picture is garbled, misspelled or made of fake letters (signs, boxes, book covers, screens), or shows a real brand's logo nobody asked for. ("The Magiey Book")
- A product in the picture doesn't look like the product in the reference picture (shape, color, label).
- Captions, subtitles, watermarks or a logo burned into the video that nobody asked for.

## Checked by code, not the picture check (for reference)
- Picture stops before the sound: frozen last frame, missing end card (basics; Darius plugin ad, 2026-12-26).
- Lip sync judged by how open the mouth is, not by frame change: head, hand and camera movement fooled the old measure into a
  false 0.36 s slip, and the "fix" pushed the voice 0.3 s early on Maya's UGC ad and the Darius plugin ad (Joseph caught it).
  Never move a clip's sound unless the mouth-opening reading AND a look at the lip-closing words (p, b, m) both agree.
- Voice with a still mouth: the talking tool closed Darius's mouth in a smile for his whole last line "Search Spark Studios
  for Claude" (mouth still, judged on the transcript's word timings; Joseph caught it 2026-12-26). Fix without a remake:
  `news_ad.py --card-at` fades to the end card while the voice finishes.
- Wrong shape: a wide video when tall was ordered (`--shape`; remake 07 came back 1280x720).
- Voice out of time with the lips, or drifting further off clip by clip (lip sync; Maya UGC 0.36 s, Aunt Eva).
- Words dropped, repeated or changed by the talking tool (words, with `--script`).
- Mouth keeps moving in pauses (silent mouth).
- Face suddenly changes size or vanishes (face steady); frozen stretches (`--expect-motion`); black or white flashes.
- Sound jumping at a cut, clipping, too quiet or too loud.
- AI tool names hidden in the file (hidden labels). Customer videos keep the AI service's own signed label: the desk ignores that line.
- Not checkable by machine yet, so a person listens: a robotic or wrong voice (use the character's saved voice, never stock voices).
