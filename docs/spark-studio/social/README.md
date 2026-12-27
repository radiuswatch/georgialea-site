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

## First posts on Spark's own accounts (2026-12-25)
Joseph: "Let's post everything that we have for the studio" and "Let's set studio ads to go straight to YouTube also".
- 37 posts on creator `sparkstudios`, 2026-12-26 to 2027-01-04 (New York time), approved automatically (rules check passed):
  - each day, Dec 26 to Jan 3: 09:30 Maya Business suite ad, tall (TikTok, Instagram, YouTube); 13:00 holiday studio ad video (same three);
    16:30 a holiday ad picture (Instagram); 20:00 that day's Maya ad, wide (YouTube only)
  - 2027-01-04 13:00 the photo-fix ad.
  Videos reuse the stored files from the other creators' posts (same media ids).
- Captions: the other creators' captions with the links retagged `?a=spark-…`, #christmas/#holidaygifts removed, and "make/made"
  reworded to "create" (rule 13).
- Left out (words on screen break the rules): holiday ad 05 ("Make professional ads"), holiday card ("Make yours today"), kids' book
  ("Make yours", never approved), fine print ad ("Opening soon" button, "what you make"). Recreate them with new wording if wanted.
- Still booked on the six other creators with the old "make" captions (approved before rule 13): holiday 04-08 and 10, photo fix.
- Backup: site-backups/creators-2026-12-25-before-spark-posts/creators.json.

## Spark ads on every creator (2026-12-25)
Joseph: "Post all spark studio ads to all of our creators social media accounts make it priority ASAP", then "Yes everywhere"
(this lifts the earlier "studio content stays off Emma and Bailey" rule for Spark ads).
- Zuri, Darius, Elena, Solomon already had 37 of the 41 Spark ads; the 4 newest (news Maya/Darius, plugin Maya/Darius) were
  added Dec 26–27 (16 posts, notes "Spark priority cross-post").
- Dog Lovers and Cat Lovers: all 41, 3 a day (about 10:30, 14:00, 19:30 ET), Dec 26 → Jan 8, newest 4 first (82 posts).
  Dog Lovers videos on TikTok, Instagram, Facebook (pictures Instagram + Facebook); Cat Lovers videos TikTok + Instagram,
  pictures Instagram. Not on the Emma and Bailey YouTube channel: it uploads with our own Google quota (about 6 uploads a day
  for all channels) and is set as made for kids.
- The posts reuse the Spark media files (no copies, saves about 280 MB). Links carry ?a=<ad>-<creator> for tracking.

## Facebook Page (2026-12-26)
Joseph created the Spark Studios Facebook Page (managed from the same Facebook login as Dog Lovers and Zuri Vale) and connected it
in Upload-Post. All three creator profiles see all three Pages, so creator-poster.php `up_fb_page` now picks the Page whose name
matches the creator's name (before, it took the first Page, which would have sent Dog Lovers and Zuri posts to the new Spark Page).
Checked: sparkstudios → Spark Studios, doglovers → Dog Lovers, zuri → Zuri Vale. When connecting a new Page, tick ALL the Pages
again on Facebook's list: the list replaces the old one, and an unticked Page stops posting.
The 41 Spark ads were already sent for TikTok/Instagram/YouTube, so a Facebook-only copy of each was booked at the same time
(Dec 26 → Jan 4, notes end "(Facebook copy)").

## X (2026-12-26)
Joseph: "Yes set up X for Spark Studios". Account @Sparkstudios220, connected in Upload-Post (profile creator_sparkstudios).
creator-poster.php now sends platform 'x': one post (x_long_text_as_post), text = the caption's first paragraph with #ad first,
then hashtags while under 270 characters, all links removed (Upload-Post strips links on X and bills a post with a link about 13x).
41 X-only copies of the Spark ads booked at the same times, Dec 26 → Jan 4 (notes end "(X copy)"). X stays Spark only:
App Planet's buyers are on Facebook/Instagram, and Dog Lovers is a kids' brand.

## App Planet USA creator card (2026-12-26)
Joseph: "Add app planet up a creators card in the admin with connection for TikTok YouTube and x". Creator id `appplanet`
(Upload-Post profile creator_appplanet), added to creators.json; connect link made for TikTok, YouTube and X. The admin's
Connect Accounts button now offers X for every creator. Not on Instagram/Facebook here (Joseph asked for these three).

## Instagram account fix (2026-12-27)
Spark Studios' Upload-Post profile was connected to the wrong Instagram, **spark_studios220** (with an underscore).
The real account is **sparkstudios220** (no underscore; it has the bio and site link). Joseph reconnected it on 2026-12-27;
the API now reports handle `sparkstudios220`. Three one-time ads were reposted there that day (Maya kitchen 10:30,
Maya news 14:30, Darius plugin 19:00 ET). The underscore account can be deleted later. Check a handle with
`up_http('GET', '/uploadposts/users/<profile>')` → `social_accounts.instagram.handle`.
