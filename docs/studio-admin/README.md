# App Planet admin → Studio tab

`studio-admin.php` is a copy of `public_html/appplanetusa/portal/studio-admin.php` (App Planet USA admin, tab `admin.php?tab=studio`).
Read-only view of Spark Studio (`studio/` in this repo, data in `/home1/thrypjmy/studio-data/`): status of the keys,
top-up money (live vs test), AI cost estimate, credits people still hold, accounts, creations (with errors) and credit history.
Keys, limits and giving credits stay on https://appplanetusa.com/studio/admin/ (linked from the tab).
`portal-studio-tab-2026-12-20.diff` = the two small changes to the live admin.php (route) and lib.php (tab, badge = failed today).
Backups of the files before the change: `/home1/thrypjmy/portal-backups/*.2026-12-20-pre-studio`.

## Claude & ChatGPT plugin card (2026-12-25)
Joseph: "add the tracking for new downloads and installs in the admin". `ssa_plugin_html()` in studio-admin.php, shown under Site visitors:
installs (AI apps that registered with the connector, `studio-data/oauth/client-*.json`, grouped by app name), connected accounts
(users' `apps`), creations and credits spent from apps (jobs with `via`), plugin page visitors and "Copy" clicks on claude.html
(`studio/track.php` events `pview` / `pcopy`, stored as `plug` in `stats/<day>.json`), and GitHub stars/forks/watchers for the
Claude Code plugin's public repository (set `SSA_PLUGIN_REPO` = 'owner/repo' once it exists; cached 6 hours). GitHub download
(clone) counts need a GitHub token and are not shown. Backup: site-backups/plugin-tracking-2026-12-25.
- 2026-12-25 18:58 UTC: counts zeroed (Joseph: "Can you zero the counts out"). `SSA_PLUGIN_FRESH` = start time, `SSA_PLUGIN_BASE` = test visits already on that day. Nothing deleted; set SSA_PLUGIN_FRESH to an old date to see everything again.

2026-12-26: the Waitlist box was removed from the Studio tab (Joseph: "The waitlist is still showing on my dashboard you can
remove it site is open now"); the list stays in studio-data/waitlist.json. The header no longer says "test version".
