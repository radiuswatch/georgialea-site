# Direct YouTube connection (2026-12-18)

Joseph: "Set up the YouTube API option". This is a second route to the Dog Lovers channel ("We love Dogs") that doesn't go through
Upload-Post. The same day, Upload-Post refused to create a playlist ("youtube_shared_budget_exhausted": its shared daily YouTube
management allowance ran out). Uploads through Upload-Post still work.

## What is on the server (App Planet portal, live only; copies here)
- `portal/youtube.php`: library + Admin → YouTube tab. Functions:
  - `yt_api($method, $path, $query, $json)`
  - `yt_playlist_create($title, $desc, $privacy)`
  - `yt_playlist_add($pl, $video, $pos)`
  - `yt_upload($file, $meta)`: resumable upload. `$meta` takes `kids`, `ai` (containsSyntheticMedia) and `publish_at`.

  The settings live in `portal-data/youtube.json`: client ID, secret, refresh token, channel and log. Never print, commit or read
  this file into chat.
- `portal/youtube-callback.php`: Google sends the browser back here after sign-in. Only owners and admins can use it, and it checks
  the state value.
- `admin.php` + `lib.php`: the YouTube tab hooks (`admin.php.diff`, `lib.php.diff`). Backups:
  - site-backups/portal-admin.php-2026-12-18-before-youtube
  - site-backups/portal-lib.php-2026-12-18-before-youtube

## Joseph's one-time Google setup
1. Go to https://console.cloud.google.com and sign in with the Google account that owns the channel. Make a new project, e.g.
   "App Planet YouTube".
2. APIs & Services → Library → **YouTube Data API v3** → Enable.
3. Google Auth Platform (OAuth consent screen) → Get started:
   - app name "App Planet", his support email, audience **External**, his contact email;
   - then **Audience → Publish app** ("In production"). Apps left in Testing lose the sign-in after 7 days.
4. Clients → Create client → **Web application**. Authorized redirect URI:
   `https://appplanetusa.com/portal/youtube-callback.php` → Create. Keep the Client ID and Client secret page open.
5. Admin → YouTube:
   - paste the Client ID and secret → Save keys;
   - Connect YouTube → choose the channel's account;
   - on "Google hasn't verified this app", click Advanced → Go to App Planet (unsafe). It's his own app.
6. Press "Test the connection": it lists the channel's playlists.

Google's free daily allowance is 10,000 units. A playlist change costs about 50 and an upload far more, so keep regular uploads
on Upload-Post and use this route for playlists, channel settings and backup uploads.

## Firewall workaround (2026-12-18)
Bluehost's Mod_Security answers "Not Acceptable!" (406) to any address whose query holds an encoded link (`https%3A…`).
Google's return link carries `iss=https%3A%2F%2Faccounts.google.com` and the scopes, so the callback page never runs.
We can't change Mod_Security from cPanel ("You do not have the feature modsecurity"). Workaround: Admin → YouTube step 3.
Joseph copies the address of the Not Acceptable page and pastes it there; the page's script sends only `state` and `code`
(action `yt_paste`), which the firewall allows. A lasting fix is to ask Bluehost to whitelist `/portal/youtube-callback.php`.

## Connected (2026-12-18)
Connected to the Emma and Bailey channel through the paste step. First job: playlist "Emma & Bailey: Everyday Moments"
(public, PLb__a3rLTjyg) with the 10 content-gap Shorts g1..g10 in order. g1 failed once with "Requested entity already exists"
right after the playlist was made; adding it again at position 0 worked.

## Rule: all YouTube posts go direct (Joseph, 2026-12-18)
"From now on make a rule that all YouTube content is posted directly not through the posting service" / "You can leave what's
there just start from today". Posts already booked at Upload-Post stay there. In creator-poster.php (copy here):
- An approved post with YouTube is uploaded with the YouTube Data API (`yt_direct_send`). A future time uploads it Private with
  `publishAt`, so YouTube publishes it on time. Made for kids, AI label, Private, playlist (`yt_playlist`/`yt_playlist_add`) and
  thumbnail (`yt_thumb`) carry over. IG/TT/FB still go through Upload-Post.
- YouTube + other platforms: the post is split (`yt_split`), a YouTube-only copy (`split_from`) plus the rest.
- Only creator `doglovers` (the connected Emma and Bailey channel) can post to YouTube; never falls back to Upload-Post.
- After its time the agent checks the video; public = Posted. Editing/deleting a scheduled direct post deletes the upload while
  it is still private. YouTube's daily API quota (10,000 units; an upload costs about 1,600) allows about 6 uploads a day; when it
  runs out the post waits and is retried after midnight Pacific. Ask Google for more quota if the schedule needs more.
- Tested live: a private scheduled upload, status check and delete.

## More than one channel (2026-12-22)
Joseph asked whether I could reach his App Planet USA channel; only Emma & Bailey was connected, so Admin → YouTube got
**Other channels** with a **Connect another channel** button (same Google keys, same Not Acceptable paste step).
- The first channel keeps its keys at the top of youtube.json; others are under `more[<channel id>]`. Signing in to the same
  channel again is refused with a message. Each other channel has Test and Disconnect.
- Code: `yt_use('<channel id>')` points every yt_* call at that channel; `yt_use('')` is the first channel. `yt_channels()` lists them.
- Scheduled posting is unchanged: the poster still sends only `doglovers` to the first channel. App Planet uploads use `yt_use`.
- Backup: site-backups/portal-youtube.php-2026-12-22-before-more-channels.
- Same day: Joseph's App Planet sign-in landed in the first slot (replacing We love Dogs), probably through the old "Connect again"
  button. Fixed: every sign-in now lands in a temporary slot and only fills the first slot when it is empty or the same
  channel; any other channel goes to Other channels. App Planet USA was moved to Other channels (tested: 200). The first slot is
  empty until Joseph presses **Connect YouTube** and picks We love Dogs again. No YouTube posts were sent or waiting meanwhile.

## Old Upload-Post YouTube bookings moved to direct (2026-12-22)
Upload-Post's shared YouTube limit failed "Page of the Day: Santa's Dog Helpers, Santa's List" (7fe60fe921, Dec 22 13:00 ET).
Joseph sent the failure email and approved moving everything: that post was re-approved (direct), and all 85 future Dog Lovers
YouTube-only posts still booked at Upload-Post were cancelled there (`up_cancel`) and set back to Approved with the up_* fields
cleared, so the poster uploads them directly (earliest first, about 6 a day, Private with publishAt). 0 failed to cancel.
Backup: site-backups/creators.json-2026-12-22-before-yt-direct-move.

## Channel update (2026-12-25)
Joseph: "Look at and update all channels". Plan and full text: channel-update-2026-12-25/ (yt-proposals.json/.md).
Applied to Emma and Bailey and App Planet USA: channel description, keywords, country/language, new-visitor trailer;
13 + 15 videos got new titles, descriptions and tags (old #ad / AI lines and links kept); 7 new playlists.
Backups of the old channel text and video snippets: site-backups/youtube-2026-12-25-before-update/.
Gotcha: the first playlistItems insert right after creating a playlist often fails; re-run the add (ytfix) and it works.
Home page sections were not changed: the API no longer lets apps edit them; Joseph arranges them in YouTube Studio
(Customization → Layout). The Spark Studios channel is not on this connection (its posts go through Upload-Post, which
can't change channel settings); it needs Admin → YouTube → Connect another channel.
- Same day: Joseph connected "Spark Studios Creator" (@sparkstudioscreator, UCgWdUnhN2YEkRqNn964Jrwg) under Other channels.
  It had his banner, no text and 0 videos. Saved: description, keywords, country US, language en (backup in the same folder).
  Playlists wait until it has videos. Its scheduled posts still go through Upload-Post: after the first one (Dec 26 09:30 ET),
  check that it landed on this channel.
- Same day (Joseph: "Create playlists for the Spark channel"): 6 public playlists on Spark Studios Creator, empty until videos
  post: Spark Studios: Start Here · How to Create with Spark Studios · Spark Studios in Claude and ChatGPT · Created with
  Spark Studios · Spark Studios for Small Business · Mini Dramas by Spark Studios. Spark posts go up through Upload-Post, which
  can't add to playlists: sort new uploads in with yt_use('UCgWdUnhN2YEkRqNn964Jrwg') + yt_playlist_add (Maya Business suite
  ads → Small Business + Created with; news ads → Start Here; help videos → How to Create; plugin videos → Claude and ChatGPT).
- Same day (Joseph: "Add the Spark videos to the playlists after they post"): yt-spark-sort.php, run from the creator-poster
  cron (does work at most once an hour). Lists the Spark channel's uploads, puts each new one in "Created with Spark Studios"
  plus any playlist whose keyword rule matches (YSS_RULES: Claude/ChatGPT/plugin, Mini Drama, how-to, small business /
  Brand Vault, Start Here). Handled videos kept in portal-data/yt-spark-sorted.json; failed adds retry next hour.
  By hand: `php yt-spark-sort.php --now --dry`. Backup: site-backups/portal-creator-poster-2026-12-25-before-spark-playlists.

## Custom Drawings playlist (Joseph, 2026-12-28)
"Add it to Spark Studios YouTube channel playlist name it Custom Drawings". New public playlist "Custom Drawings"
(PLTEe5ezeYbFA) on Spark Studios Creator. First video: "369 Estates: 3D Walkthrough" (f2gZrrg1geU, with the clips' own music; the first upload llRuBLKAnLU had the sound stripped by mistake and was deleted), the 13 clips from the
Drive folder "369 Estates walkthrough" joined in order (8:52), uploaded direct. The hourly Spark sorter will also
put it in "Created with Spark Studios".
Second video (2026-12-29): "369 Estates: Lifelike Film Tour" (0LggLLpbkfw, 2:05 with the Spark mark top-right and a wide "Created in Spark Studios" end card; replaced dVrrr9vXNsA, deleted; made by the other session in Spark
Studios; Drive "369 Estates Lifelike Film Tour.mp4", fetched through a temporary link-shared copy that was then trashed). QA PASS.
