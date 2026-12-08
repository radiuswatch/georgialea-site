# Admin users & roles (2026-12-08)

Joseph: "I would like to create a dropdown roles for users partner that they can't change any keys or make changes to anything."
Both admins (App Planet USA portal and ClipNow Admin), everything visible read-only.

- **One shared list** for both admins: `/home1/thrypjmy/portal-data/admin-roles.json` (`{"users": {email: {role, added, by, changed}}}`).
- **Roles (dropdown):** `viewer` = View only (Partner), `admin` = Full admin. The owners (App Planet `ADMIN_EMAILS`, ClipNow
  Settings → "Who can sign in: owners") always have full access, are never on the list, and are the only ones who can change it.
- **Where:** App Planet admin → **Admin Users** tab; ClipNow Admin → Settings → **Admin users & roles**.
- **View only is enforced on the server:** App Planet `admin.php` refuses every POST from a viewer (and hides the forms);
  ClipNow `index.php` refuses every `do=` except sign out, and the Settings page (keys) is not shown to viewers.
- **Sign-in codes** for people on the list go only to their own inbox (owners' codes still go to both owner inboxes). ClipNow keeps
  each non-owner's code in its own file (`clipnow-data/admin-code-<hash>.json`).
- Roles are read on every request: changing or removing someone applies at once (ClipNow signs a removed person out).
- The "Switch to ClipNow / App Planet" button works for viewers too; each side applies the role itself.

Files: ClipNow in `clipper/admin/` (lib.php, index.php, sso.php). App Planet changes are in `apportal-admin-roles.diff`
(owner emails replaced with placeholders). Server backups: `site-backups/*-2026-12-08-before-admin-roles.php`.
Also fixed on 2026-12-08: the App Planet Today tab crashed (`PAY_CHART_CATS` used before it was defined); the two chart
constants now sit at the top of admin.php.
