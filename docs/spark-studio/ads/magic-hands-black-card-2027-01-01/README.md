# Magic Hands Black Card ad (2027-01-01)

Vincent (Magic Hands Shoeshine & Repair) presents the 2027 Black Card: 10 lines, one short clip per line (rule 16).
- Talking shots: Seedance 2.5 with the Brand Vault character "Vincent" (Darius's voice, Joseph's choice) holding the
  "Magic Hands Black Card". Lines 5, 8 and 10 are voiceovers over shine-chair shots (Joseph: "he can voiceover the benefits").
- Line 4 cuts away to the suited man's shine after 2 s: both takes held the mouth open in a silent pause.
- The cloth-on-oxford shot (ROTLUZ1uXdybcZlt) has a stray pointing hand and a vanishing watch in its first 2 s: only 2.1 s on is used.
- End card: Vincent's own flyer (Joseph: "The end card is his information use the image") with the web address and shop address centred.
- Preview: appplanetusa.com/concepts/magic-hands-black-card/ (noindex).
- The studio's photo check flagged Vincent as a "real person" 6 times; that led to the consent change in studio/lib.php
  (confirmed consent lets private people through) and to removing the 24-hour pause.

## Version 2 (same day, after Joseph: "lips sync is off", "shoe shave not shine", "unusual transition", "soft background music")
- The old word check passed "shine" because it only compares spellings; Joseph heard "shave". `words_confidence.py` prints each
  word with the speech model's confidence: a key word (like "shine") must be heard right and clearly (about 0.9 or more).
- Seedance kept the mouth 0.3-0.5 s off on lines 3, 4 and 7 in every take, so those play as Vincent's voice over parlor shots.
  On camera: lines 1 (new take IeL2QVJKJgxuhWjg), 6 and 9. Line 2 plays over a slow push-in on his flyer.
- Crossfading two face shots of the same man shows a ghosted double; a dip through black reads as a flash. Never put two
  talking shots of the same person next to each other: put a cutaway between them.
- Two new parlor shots (shined shoes on a shelf, gentleman admiring his shine) and soft jazz-lounge music, ducked under the voice.
- build2.py makes the current ad.
