# App Planet admin → Studio tab

`studio-admin.php` is a copy of `public_html/appplanetusa/portal/studio-admin.php` (App Planet USA admin, tab `admin.php?tab=studio`).
Read-only view of Spark Studio (`studio/` in this repo, data in `/home1/thrypjmy/studio-data/`): status of the keys,
top-up money (live vs test), AI cost estimate, credits people still hold, accounts, creations (with errors) and credit history.
Keys, limits and giving credits stay on https://appplanetusa.com/studio/admin/ (linked from the tab).
`portal-studio-tab-2026-12-20.diff` = the two small changes to the live admin.php (route) and lib.php (tab, badge = failed today).
Backups of the files before the change: `/home1/thrypjmy/portal-backups/*.2026-12-20-pre-studio`.
