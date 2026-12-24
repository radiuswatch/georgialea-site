# Listing video tours: automatic builder

Joseph (2026-12-17): "Yes automate it but I still have to approve them".
A scheduled task runs this every hour in the main session (new sessions can't carry the credit connector). Be quiet when
there is nothing to do. Nothing reaches the agent until Joseph presses **Approve and send** in admin → Home Tours
(approvals switch on, the default). If he sends a tour back, the order returns here with his note.

**Credits:** spend only inside Joseph's standing OK per order (see the bottom of this file). Never for unpaid orders. If an
order needs more than the OK (redos included), stop on that order and ask Joseph.

## Steps (helper: `docs/listing-videos/tours.py`)
1. `python3 docs/listing-videos/tours.py pending`. No lines: reply only "No tour orders." and stop.
2. For each order (in the order `pending` lists them: plan members first, they are promised the same day), work in `$SCRATCH/tours/<oid>/` (scratchpad, never the repo: photos are customer data).
   If `files_ready` is false, skip it this run (the server's 5-minute check writes the private photo copies).
   1. `tours.py fetch <oid> DIR` gets the photos, music, headshot/logo, `job.json` (what tour.py reads) and `clips.json`.
   2. Look at every photo. Not a real-estate photo, or not family-friendly: stop on that order and tell Joseph.
      Read the agent's notes (in the fetch line) and any `redo_note`.
   3. **Clips (Spark Studios, 35 studio credits each; Joseph 2026-12-24: "I want everything we have to come from the studio"):**
      `bash tools/studio/share.sh up DIR/photo-*.jpg` gives a KEY and one short-lived link per photo. Fill
      `clips.json` with, for each photo, one camera move that fits the room ("slow smooth push in toward the
      fireplace", "slow pan left across the kitchen island", exteriors "slow drone-style push in toward the front door, slight
      rise"). For each photo call the Spark Studios `create_video` tool: model `grok`, 5 s, shape `wide`, style `none`,
      `photo_url` = its link, `photo_permission` true (the agent confirmed the rights when ordering), `max_credits` 35, prompt =
      the camera move + "The room stays exactly the same; nothing appears or disappears; no people, no text." Poll
      `check_creation` every 30 s; download each finished video with `node tools/studio/dl.cjs URL DIR/clips/c<N>.mp4` (curl is
      blocked on studio links). As soon as every clip has finished, run `bash tools/studio/share.sh rm KEY` (the photos must
      not stay online). Failed clips are refunded by the studio automatically.
      (Before 2026-12-24 this step used Higgsfield; tested on the studio 2026-12-24 with the sample house: 35 credits, clean.)
   4. Run `python3 -I tools/video-qa/qa.py DIR/clips/c<N>.mp4 --expect-motion` on every clip (it must end QA PASS: no jumps,
      flashes or frozen stretches), then look at its stills.jpg and also check stills at 1 s, 2.5 s and 4.5 s: walls bending, objects appearing/vanishing/melting, a changed room,
      people or text = redo that clip once with a gentler move ("very slow push in"). Still bad: make a free still-photo
      move instead: `ffmpeg -loop 1 -i photo-N.jpg -vf "scale=2560:-2,zoompan=z='1+0.0008*on':d=150:s=1280x720:fps=30"
      -t 5 -pix_fmt yuv420p clips/cN.mp4`.
   5. `tours.py build DIR`: makes the phone + wide tours (and for member kit orders the MLS version, the Just Listed / Open
      House / Just Sold clips and the QR code) and prints a check line per file. Every line must say OK.
   6. Watch both tours (stills every few seconds): address, price and facts spelled as the agent typed them, room names on
      the right rooms, agent card right, music present (unless "none"), trial orders show the SAMPLE watermark.
   7. `tours.py upload <oid> DIR`. Within about 5 minutes the server moves the order to "Final check" and emails Joseph
      "Approve: video tour of …". He approves or sends it back in admin → Home Tours.
   8. Keep `DIR` until the order is delivered (a redo reuses the good clips and only remakes what his note asks for);
      delete it after delivery.
3. Report to Joseph in one short line per order: address, photos, credits used (balance before → after), "waiting for your OK".

## Redo (Joseph sent it back)
`pending` shows `redo: true` and his `redo_note`. Reuse `DIR/clips` if they are still there (else fetch again and remake the
clips, which costs credits again). Fix what the note says, then build and upload as above. The server keeps the rejected
files as `rejected-<time>-phone/wide.mp4`.

## Rules
- Customers only ever see "App Planet USA" / "our video studio": no tool or model names in titles, file names, metadata or
  emails (tours.py checks the files). Never email agents yourself; the server does it after Joseph approves.
- Photos, clips and tours never go in the repo, on Drive, or anywhere public.
- If the Spark Studios balance (`get_balance`) is under 500, make nothing and tell Joseph (the promise is the same day, within 12 hours, for plan members and 24 hours for everyone else).

## Joseph's standing OK
**Studio credits: NOT SET YET.** The old OK was "Go 60 per tour" in Higgsfield credits (2026-12-18). Studio clips cost 35 studio
credits each (12 photos = 420), so until Joseph gives a new standing OK in studio credits, ask him "Go N" for every order.
Never more for one order than he OKs; never
for unpaid orders. Free first tours (offer until Jan 1, order `promo: free-first`, status paid) count as paid orders here.
An order that would need more (e.g. 13+ photos, or redos past 60): stop on it and ask Joseph "Go N".
