# New Features ads (2026-12-31)

Joseph: "Let create the 3 ads with a tip banner that says New Features", then "Use the new site design". "Go 222": 9 GPT Image 2
pictures (6 each) + 3 Kling 3 Pro moving shots (56 each) = 222 credits ($2.22) at cost.

- Ad 1 "Up to 3 kids in one movie", ad 2 "Their own super suit" (color + first letter), ad 3 "The Big Race Adventure"
  (post only once the race is live on the site).
- Made-up children only: Leo (boy, red, L), Ava (girl, pink, A), Mia (girl, teal, M). Pictures from make_movie.pic_spec with the
  hero photo text swapped for a written description (`picture-prompts.json`); Emma and Bailey in costume (whole-movie rule).
- Built with `tools/movie/nf-ad.py adN.json <folder with a1..c3.jpg and m1..m3.mp4> adN.mp4`: new site design (cream, dark green,
  berry, Familjen Grotesk), berry "New Features" banner on every shot, 0.6 s crossfades, end card with prices, "Try it today",
  doglovers.space/movie and the name centred, hero march at about -16 LUFS. All three QA PASS (ad 1 warns at the crossfade into the
  jumping shot, checked by eye: fine).
- Preview: appplanetusa.com/concepts/movie-new-features/ (noindex). Not posted yet. Videos stay out of the repo (scratchpad build).
