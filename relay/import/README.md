# ClipNow video import relay

Lets the ClipNow Studio import a campaign video from a **Google Drive** or **Dropbox** share link. Browsers can't download
those files directly from another website, so the Studio asks this small Cloudflare Pages Function, which:

- only fetches Google Drive and Dropbox files, and only answers pages on clipnow.vip (plus 127.0.0.1 for local tests);
- streams the bytes straight through to the clipper's browser and stores nothing;
- lists the videos in a publicly shared Google Drive folder (`/fetch?list=<folder link>`).

Live at `https://clipnow-import.pages.dev/fetch`. Deployed as a Pages project with Functions (the Cloudflare account has
no workers.dev subdomain). Build with `npx wrangler pages functions build functions`, then upload the bundle as a Pages
deployment.
