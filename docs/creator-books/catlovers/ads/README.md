# Cat Lovers TikTok slideshow ads

There are 6 photo slideshows for the Cat Lovers TikTok account (@cat.lovers195). Each slide is 1080x1920 and the ads show no prices.

| Post | Date and time (ET) |
|---|---|
| Intro: 3 new books | Dec 3, 20:00 |
| Kitten Playtime | Dec 4, 18:30 |
| Cat Breed Mandalas | Dec 5, 18:30 |
| Stained Glass Cats | Dec 6, 18:30 |
| Posters | Dec 7, 18:30 |
| Personalized cat book | Dec 8, 18:30 |

- `slides.py` writes the HTML slides into `out/<post>/` and `render.cjs` renders them to JPG. Both run from the scratchpad, next to the `cat/` and `daily/` art folders.
- `posts.py fresh.json` adds the media and the approved posts to `creators.json`. The posting agent (`creator-poster.php`) then schedules them with Upload-Post on the `creator_catlovers` profile.
- `media.json` holds the media ids; their files are in `portal-data/creators/<id>.jpg`. `post-ids.json` holds the post ids.
- Every caption starts with `#ad`, carries the AI line and ends with "The link is in my bio."
- Backup: `site-backups/creators-2026-12-03-before-catlovers-tiktok-posts.json`.
