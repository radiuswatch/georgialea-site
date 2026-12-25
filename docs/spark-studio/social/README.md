# Spark Studios social pictures (2026-12-25)

Joseph: "I need the spark icon and background for TikTok, facebook and instagram". Then, of the choices: "I like to use this one"
(the icon on the dark glow), so that is the profile picture.

- Build: `python3 make_social.py OUTDIR` (no AI, no credits). Same look as the ads' end card: dark background, soft blue/purple/teal glows,
  the blue-to-purple Spark icon with the white star from `studio/img/favicon.svg`.
- Files: spark-profile-1080.png (profile picture), spark-facebook-cover.png (1640x624), spark-background-1080x1920.png (stories / pinned
  post), spark-highlight-1080.png (Instagram highlight cover, same design as the profile picture),
  spark-youtube-banner.jpg (YouTube banner 2560x1440, words inside the 1546x423 phone strip).
- Preview for Joseph (noindex): https://appplanetusa.com/concepts/spark-social/

## Spark Studios as an App Planet creator (2026-12-25)
Joseph: "We will add Spark Studios as a creator in the admin card like the others".
- portal-data/creators.json: creator `sparkstudios` (name Spark Studios, link page https://sparkstudiosai.com/, niche "AI pictures,
  videos & Mini Dramas"), photo = media `4d6b9bb87c` (the profile picture, 640px, in portal-data/creators/).
- Accounts (Joseph created and connected them in the posting service, profile `creator_sparkstudios`, 2026-12-25): TikTok
  @sparkstudios220, Instagram @spark_studios220, YouTube @sparkstudioscreator. `ig` / `tt` saved in creators.json.
- Mailbox sparkstudios@appplanetusa.com set up through the mail relay (standing rule for new creators).
- Backup: site-backups/creators-2026-12-25-before-sparkstudios/creators.json.
- Posting (2026-12-25, Joseph: "when we start creating content for the studio it gos directly to all its accounts only"): a Spark post
  goes out under profile creator_sparkstudios only (TikTok, Instagram, YouTube). `creator-poster.php` now sends YouTube straight to the
  channel only for the Emma and Bailey creator (YT_DIRECT_CREATOR); every other creator's YouTube goes through its own profile together
  with its other accounts. Backup: site-backups/portal-2026-12-25-before-spark-youtube/creator-poster.php.
