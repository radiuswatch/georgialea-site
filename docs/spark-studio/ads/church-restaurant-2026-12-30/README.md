# Church and restaurant sample ads (2026-12-30)

Joseph: "Yes 2 church 1 restaurant ads", then for the restaurant "incorporate several different cuisines like Mexican,
Italian, and barbecue" and "Add seafood". For the churches and restaurants outreach (docs/sales/churches-restaurants-week.md).

- church1: weekly church videos (Spark Studios, sparkstudiosai.com), 22.3 s.
- church2: church website and app (App Planet USA, appplanetusa.com, from $999.99), 21.6 s.
- restaurant: food ads posted every week, Mexican, Italian, barbecue and seafood shots (sparkstudiosai.com), 18.8 s.

Voice Evie, one music bed, 12 GPT Image 2 pictures turned into Kling 3 Pro 5 s shots. The call to action is spoken over the end
card; end card bottom centred. All three passed qa.py --expect-motion (warnings were the planned cuts, a head turn in church2,
and the voice starting after a pause on a cut). Actual cost about 840 credits ($8.40).
Preview: appplanetusa.com/concepts/church-restaurant-ads/ (noindex). Not posted yet.

Rebuild: `python3 build.py SRC OUT` (SRC holds vo1-3.mp3, music.mp3 and the shots c1a c1b c1c c2a c2b c2c r1 rmex rita rbbq rsea r5).

## Church ad 2 remake (Joseph: it reused ad 1's shots and should show each thing as the narrator says it)
Six new shots, each starting on its spoken word (build.py now accepts a word as the start point): laptop church website,
Give button on a phone ("giving"), sermon on a tablet ("sermons"), events on a phone ("events"), the cross app opening ("own"),
a family reading the devotional ("members stay close"). The app shot had a made-up word on the phone screen; it was smoothed out
(ffmpeg delogo) and the shot starts at 2.4 s so the tap and cross screen show. Cost 372 credits ($3.72). qa.py PASS.

## Posted
See ../family-photos-2026-12-30/README.md (booked together, 2026-12-30 and 12-31).
