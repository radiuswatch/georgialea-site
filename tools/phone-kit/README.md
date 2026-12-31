# Phone kit (rule 25)

Joseph, 2026-12-31: "We will use these on every build" / "Make it a rule". Every site, page set or template gets:

1. **Home Screen icon + manifest**: `apple-touch-icon.png` (180 px), `icon-192.png`, `icon-512.png`, `manifest.json`
   (`display: standalone`), linked in `<head>`.
2. **Share button**: needed because a page saved to the Home Screen has no address bar.
3. **"Save to your Home Screen" steps** at the bottom (iPhone/iPad Safari, Android Chrome). Hidden once the site is opened from the Home Screen.
4. **Free phone notifications** (web push, no paid service) where the site has news to send. This part is site-specific: copy the
   movie site (`movie/push.php`, `movie/sw.js`, push_* in `movie/lib.php`, bell in `movie/p.php`). Text messages stay off.

`phone-kit.js` does 2 and 3 on any site with one line in `<head>`:

```html
<link rel="manifest" href="/manifest.json"><link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta name="apple-mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-title" content="Short Name">
<script src="/phone-kit.js?v=1" data-accent="#ea580c" data-name="Business Name" defer></script>
```

It skips `/admin` pages and is hidden when printing. Optional `data-ink` (button text colour, for light accents) and `data-heading` (step heading colour). Bump `?v=` when the file changes.

## Where it is live (2026-12-31)

All App Planet demo templates (Cloudflare Pages, files in KV `church-sites-files`, version `20261231180000`):
ap-demo-restaurant, beauty, fitness, medical, grocery, auto, jewelry, bookstore, planet-thread-demo (`ptc`) and
god-first-ministries (`gfm`, which already had its icons and push; it got the Share button and steps only).
Icons for the 9 sites are in `icons/` (drawn from each site's favicon mark). A copy of the kit and icons is on
`appplanetusa.com/concepts/phone-kit/` (noindex).

**Rollback** (the old versions are kept): set `<site>:__version` back to the old value:
d-restaurant 20261128053659, d-beauty 20261128053818, d-fitness 20261128053935, d-medical 20261128054053,
d-grocery 20261128054211, d-auto 20261128054328, d-jewelry 20261128054445, d-bookstore 20261129050504,
ptc 20261128014535, gfm 20261130011311.

**Next real deploy of a demo**: the framework source (shop/demos, gfm, pt) does not have the kit yet, so a fresh
`deploy-all.sh` / `deploy.py` would drop it. Before redeploying, copy `phone-kit.js` and the site's icons into its `public/`
folder and add the `<head>` lines above to its `index.html`.

The church demo already showed React hydration warnings (#418/#425) before this change. They are not caused by the kit.
