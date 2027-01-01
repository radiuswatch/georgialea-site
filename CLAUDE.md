# Read this first

This repo is **public**. Never commit keys, passwords, personal email addresses, customer data or server data.

## Start every session here
1. Read **MASTER.md** in the owner's Google Drive folder "Card Studio" (starred). It lists every project, where each one lives,
   all standing rules and the open to-do list. Then read **PLAYBOOK.md** in the same folder for the full history.
2. The owner works in one master session ("ClipNow deployment to clipnow.vip"). Do not archive "Card Studio – Phase 1 gate":
   it hosts the hourly Card Designer task.
3. After any change: commit it here (ClipNow) or add a PLAYBOOK section (App Planet USA, cards, GALEA), and save MASTER.md /
   PLAYBOOK.md back to Drive.
4. **Standing rule (Joseph, 2026-12-02): "Always update main at the end of each session."** Work happens on a `claude/…`
   branch; when a session's work is committed and pushed, also fast-forward `main` to it (`git push origin HEAD:main`).
   Fast-forward only: if `main` has commits the branch lacks, merge them in first; never force-push `main`.
5. Server helpers (list/read/save/upload through cPanel) are in `tools/cpanel/` (see its README). Anything kept only in a
   session's scratchpad is lost when the session ends: put tools and sources in this repo, notes in MASTER.md / PLAYBOOK.md.

## Golden rules for live sites
1. **Sync before you edit.** Download the live file and compare it with this repo. If the server has changes the repo doesn't,
   three-way merge them in first. Never upload over work you haven't seen (this lost server-side work once, on 2026-11-25).
2. **ClipNow's source of truth is this repo** (`clipper/`). Deploy with `scripts/deploy-clipnow.ts`
   (`CPANEL_HOST=cpanel.clipnow.vip:443 CLIPNOW_DOCROOT=/home1/thrypjmy/public_html/website_05f463c5`). It uploads only changed
   files and never deletes server files.
   **Always pass `CLIPNOW_DOCROOT` on the command line:** this environment has a `CLIPNOW_DOCROOT` variable that points at the
   unused folder `public_html/clipnow.vip` (blocked from the web), so a deploy without it goes to the wrong place. App Planet USA, cards and GALEA are NOT in this repo (see MASTER.md).
3. Back up before uploading (outside public_html), and test locally first (`CLIPNOW_HOME`, `CLIPNOW_STRIPE_BASE`,
   `CLIPNOW_MAIL_FILE` let the admin run against a fake Stripe and write emails to a file).
4. Never delete or overwrite server data (`/home1/thrypjmy/clipnow-data/`, member data, logs, analytics).
5. Bump `VERSION` in `clipper/sw.js` when pages change so phones load the new version.
6. **Never disable a digital business card** (Joseph, 2026-12-02): cards are property the customer paid for. Never take one
   offline, replace it with a notice, delete it or roll it back, even when a related site is being turned off.
7. **Never give Joseph a claude.ai link to view work** (Joseph, 2026-12-20): his iPad can't open them. Put previews on
   App Planet USA (`appplanetusa.com/concepts/<name>/`, server folder `public_html/appplanetusa/concepts/`, noindex).

8. **Never show an email address on a site** (Joseph, 2026-12-22): footers and pages say "Contact us" and open a contact
   form that emails the owner (example: Spark Studios `studio/contact.php`). Applies to every site we build.

9. **Give Joseph links and text to copy one per box** (Joseph, 2026-12-22): never in a table. Each link, caption or code he
   will paste goes in its own fenced code block with a bold label above it, so he can copy it on his iPad.

10. **Everything comes from Spark Studios** (Joseph, 2026-12-24: "I want everything we have to come from the studio"): make pictures,
   videos and voices with the Spark Studios tools (his account, at-cost prices), not Higgsfield. Photos it must read go through
   `tools/studio/share.sh` (short-lived links, deleted right after); results download with `tools/studio/dl.cjs`. Switched so far:
   listing tours and personalized coloring books (their runbooks). Older project notes that say Higgsfield are history.

11. **Check every finished video with `tools/video-qa/qa.py` before anyone sees it** (Joseph, 2026-12-24: "every safeguard … for
   any errors like movement and the big one lip sync"). Talking clips: `--talking --script "exact words"` (lip sync, mouth
   resting in pauses, words match, face steady). Moving clips: `--expect-motion`. It must end `QA PASS`; then also look at its
   stills.jpg (and lipsync.jpg). A FAIL is remade or left out, never posted or delivered. Details: `tools/video-qa/README.md`.

12. **Best models for every finished product** (Joseph, 2026-12-25): anything delivered, posted or sold is made with the top
   model of each Spark Studios tool: GPT Image 2 for pictures, Kling 3 Pro for moving shots, Seedance 2.5 (not Flash) for
   talking shots. Cheaper models only for tests and drafts nobody outside sees. Quotes use the top-model prices. Keep every
   check (rule 11 plus a frame-by-frame look): the best model still makes mistakes.
   **Top tools from the start, no swaps** (Joseph, 2026-12-25: "it cost more to keep coming back make it a rule we use all
   the top tools from the start"): never trade down to a cheaper tool for any reason (not to keep voices steady, not to save
   time). Talking shots are Seedance 2.5 with each character's natural voice saved in the Brand Vault so it stays the same;
   never the preset `_en_zh` stock voices or the talking-photo tools for anything delivered (they sound robotic). Quote the
   top-tool price up front.
   **Customers get the top talking tool only** (Joseph, 2026-12-25: "on all talking products we use the top tool no other options
   to choose from"): the studio's talking tools offer one model each, OmniHuman for talking photos and Seedance 2.5 for talking
   scenes. Kling Avatar and Seedance 2.5 Flash are retired (`'off'` in `studio/models.php`). Never add a cheaper talking model back.
   The voice list stays as it is (Joseph chose to keep every voice).

13. **Say "Create", never "Make"** (Joseph, 2026-12-25: "everywhere on the site that has Make change it to create going
   forward only use create"): on every site, page, button, email, ad and video we write, use create / creating / created.
   Where "create" reads badly, reword ("Sharpen", "Mute", "Tall version"), never "make". Code names stay as they are.
   The studio was switched on 2026-12-25 (backup: site-backups/studio-2026-12-25-before-create-wording).

14. **Always show Joseph every new ad** (Joseph, 2026-12-26: "Let me see the new ad always"): each new ad gets a preview page
   on App Planet (`appplanetusa.com/concepts/<name>/`, noindex) and its link in its own copy box, before it is posted and again
   in the message that says it was posted.

15. **The web address goes on every ad** (Joseph, 2026-12-26: "The website should go out on every ad going forward"): every
   ad picture and video shows the site's address (Spark Studios: sparkstudiosai.com) where people can read it, under the
   "Try it" button when there is one. Video ads end on an end card with the address. Older pictures without it:
   `docs/spark-studio/ads/add_web_address.py` puts it under the button (pictures and zooming videos).

16. **Talking ads: one short clip per line** (Joseph, 2026-12-26, "this is going to be the biggest issue with ads we have to
   find a way to truly minimize this"): create each spoken line as its own 3-6 s talking shot, never one long take (long takes
   freeze or drift the mouth). The last line (the call to action) is spoken over the end card (`news_ad.py --card-at`).
   Cut away from the face during long sentences. Never move a clip's sound to fix sync: remake the line. Every ad passes
   qa.py (lip sync, mouth still, silent mouth) and a by-eye lip check at p/b/m words before Joseph sees it.

   **Four checks on every talking ad** (Joseph, 2026-12-28: "Yes add them"): (1) before creating, run each spoken line through
   `tools/video-qa/words.py` (no other brand names, web addresses, hyphens, abbreviations or digits; reword, or make that line a
   voiceover); (2) check the picture before paying for any video (one product, no garbled big text, no body mistakes); (3) no zoom
   on phone screens or labels (almost still camera); (4) qa.py after, and a failed clip is remade free. Rocket Ads does 1-3 by
   itself (studio/rocket.php) and the desk does 4.

17. **Every credit amount also shows the dollar amount** (Joseph, 2026-12-27: "when you show me the credit amount add the
   dollar amount also"): write it as "2,400 credits ($24.00)". 1 Spark Studios credit = 1¢. Applies to quotes, Go requests,
   balances and reports.

18. **Only change what Joseph asks for** (Joseph, 2026-12-28: "only change something that important if I ask"): never change a
   working live page (stores, checkout, menus, layout) on your own, even to fix something you think is broken. Report it and
   ask first. (The Dog Lovers store tab bar was changed without asking and had to be rolled back.)

19. **Never post to the Dog Lovers YouTube channel** (Joseph, 2026-12-28: "Always Leave out dog YouTube channel"): it is the
   Emma & Bailey kids' channel. When ads go "everywhere", every other account gets them, never that one.

20. **Spark Studios posts go everywhere except dogs and cats** (Joseph, 2026-12-29: "Everything that we make for Spark Studios
   goes to every single social platform for each creator. Exclude dog and cat only."): every Spark Studios ad or video goes on
   every platform of Spark Studios, Zuri (TikTok, Instagram, Facebook), Darius, Elena, Solomon and App Planet USA YouTube
   (a `spark-daily:` note). Never on Dog Lovers or Cat Lovers. (Replaces the morning's "Spark Studios accounts only".)

21. **End cards: the bottom is always centred** (Joseph, 2026-12-29: "Yes always center it"): on every end card the "Try it today"
   button, the web address and the Spark Studios name sit centred. Both end card tools do it (`bottom()` in
   `docs/spark-studio/minidrama/endcard.py` and `docs/spark-studio/maya/make_suite_ads.py`); any new card uses the same helper.

22. **Every fix becomes a standard for every product** (Joseph, 2026-12-29: "Make these fixes apply to all products across the studio
   go forward"): when a check finds a problem in one video, fix it in the shared studio code so every customer product gets it. So far:
   every studio video plays at about -16 LUFS (`st_level_sound` in studio/lib.php, Episode builder, Rocket ads), end cards are
   centred (rule 21), and a watermark never covers captions.

23. **No photo-permission question in Joseph's own account** (Joseph, 2026-12-29: "if I'm doing anything in my account no need to
   ask this question"): for work in his own Spark Studios account, treat the photo-permission confirmation as given
   (`photo_permission: true`). Customer orders still follow their own runbook rules.
   **Consent is given for anything Joseph creates** (Joseph, 2027-01-01: "I have a rule that anything I do no need to ask this
   again"): never ask whether a real person in his own work (a customer like Vincent of Magic Hands, family, staff) agreed to
   appear. Note: the studio's photo check can still flag a realistic real person (rule real_person) and 6 blocks in a day pause
   the account for 24 h, so send such talking shots one at a time and stop after one block.

24. **Natural flow between shots, never rushed** (Joseph, 2026-12-30: "I'm not in a rush it always need to be a natural flow between
   shots"): every video and ad gives each shot time to be seen (stills about 2.5-3 s, moving shots play their full action, waves end
   before the cut) and blends shot to shot with a soft crossfade (about 0.6 s) rather than hard cuts. Narration lines start with
   their part. Example: `docs/spark-studio/ads/family-photos-2-2026-12-30/build.py` (XF, xfade chain).

25. **Every website build gets the phone kit** (Joseph, 2026-12-31: "We will use these on every build", "Make it a rule"): every new
   site, page set or template we build, and every App Planet demo template, includes (1) a Home Screen icon (apple-touch-icon 180 px +
   192/512 px icons) and a web app manifest; (2) a Share button (navigator.share, copy-link fallback), because a page saved to the Home
   Screen hides the address bar; (3) "Save to your Home Screen" steps at the bottom for iPhone/iPad (Safari Share > Add to Home Screen)
   and Android (Chrome ⋮ > Add to Home screen / Install app); (4) free phone notifications (web push, no paid service) wherever the site
   has something to tell people (an order is ready, a new post or event): bell button, sw.js, subscription saved server-side. Copy the
   working version from the movie site (movie/p.php bell + Home Screen steps, movie/push.php, movie/sw.js, movie/manifest.php,
   push_* functions in movie/lib.php). Text messages stay off until Joseph says sales support paying for them.

26. **Every build is secure from the start** (Joseph, 2026-12-31: "All builds we create for inhouse or a customer should cover all of
   these possible issues so we don't have to every go back to check them"): every new site, page, app, tool or customer build passes
   `docs/security/BUILD-CHECKLIST.md` (the 20 attacks from the security review: header login bypass, price tampering, promo and trial
   reuse, unverified sign-ups, email enumeration, open databases, CDN scripts, file paths, server fetches, redirects, rate limits,
   chatbot leaks, exposed files, subdomains) before it goes live, and reports attack signs to the security alerts.

## ClipNow ads
Rules and voices: `docs/clipper-u/why-ads/VOICES.md` and `TODO.md`. Every finished ad also goes into the affiliate library
(`clipper/promo/` + `clipper/promo/videos.json`).

## Commits
End commit messages with the attribution lines the session gives; no model names in commits or code.
