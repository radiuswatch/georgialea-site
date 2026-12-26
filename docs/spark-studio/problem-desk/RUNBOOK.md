# Spark Studios problem desk: hourly run

Joseph, 2026-12-26: "a live terminal that these customer roadblocks can come through as they are creating ... corrected on
the fly". Approved: free remake button, problem desk, **remakes up to 1,100 credits each (our real cost)**, and automatic
checks on every talking video.

**The rule (Joseph, 2026-12-26):** "only honor a redo if the system flags that something with the video is off ... if not
redo is rejected with the note why". A fix or a free redo happens ONLY when `qa.py` itself registers a FAIL (the "hidden
labels" line doesn't count). Your own opinion of the stills is never grounds for a free redo. desk.py enforces this.

How entries arrive (studio/desk.php):
- `auto`: every finished talking video (saved people on the top talking model) is added for a check.
- `customer`: the person tapped "Something's wrong?" on a video (Joseph also gets an email). These come first.
  There is no customer remake button.

What `check` looks at: lip sync, words, mouth at rest, face, glitches, flashes, sound, the shape they ordered, and a picture
check of 9 frames against their request, their Brand Vault pictures (right person, right product) and every mistake we've
run into (`tools/video-qa/known-mistakes.md`). A new kind of mistake that slipped through → add one line to that file.

**One redo per item (Joseph, 2026-12-26):** "There is only one redo per item if the redo comes back not to their liking they
have to pay for it again". An item that was fixed, redone or turned down, or is itself a redo, gets no more free redos: the
studio hides the report button on it, redos get no automatic check, and desk.py refuses `fixsync`/`remake` and `reject`
closes it with the "already had its one free redo" note.

## Each run
1. `python3 tools/studio/desk.py list`. If it prints "(desk is empty)", reply only "Desk clear." and stop.
2. For each entry, customer reports first: `python3 tools/studio/desk.py check ID`, then:
   - Only "lip sync: mouth before the voice by X s" fails → `desk.py fixsync ID X` (re-checks; uploads only on PASS; the
     customer sees "We fixed the timing"). If it still fails → `desk.py remake ID`.
   - Any other FAIL (face changed, words, jumps, flashes, silent mouth, story/picture check, wrong shape...) → `desk.py remake ID`. It refuses on its own
     when the real cost is over 1,100 credits: then tell Joseph the creation and the cost and wait for "Go N".
   - Check PASSES:
     - customer report → `desk.py reject ID` (closes it; the customer sees a note listing what passed and that a free redo
       is only given when the check finds a problem; they can use Fix it to create a new version at the normal price).
     - auto entry → `desk.py set ID ok "QA PASS"` (no note: the customer didn't ask).
   - Job missing or not a video → `set ID wont "<why>"`.
3. Report one short line per entry (what it was, what the check found, what you did). Never print customer emails; never
   show AI tool names to customers; never email customers.

Notes:
- The "hidden labels" line in QA is ignored here: the only maker name in a delivered video is inside its signed AI content
  label (C2PA), which tells platforms the video is AI-generated. Customer videos keep it untouched.
- fixsync keeps the old file (`file_prev`) and points the creation at the fixed one. We never add labels of our own to a
  customer's file (Joseph, 2026-12-26: labeling their content is their responsibility); re-encoding drops the AI service's
  own signed label as a side effect.
- Remakes cost the customer nothing; the studio's daily spending cap still applies.

## Free picture redo is live (2026-12-26)
Deployed as spark-123 (backup: site-backups/studio-2026-12-26-before-pic-redo). Tested locally first: a Free redo button on
every finished picture, 3 redos worked and were free, the 4th that day refused ("That's your 3 free picture redos for today"),
a second redo of the same picture refused. Demo pictures and pictures from Upscale, Cut-out and Join never get a free redo.
