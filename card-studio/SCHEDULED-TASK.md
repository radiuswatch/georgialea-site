# Prompt for the "Daily Card Designer check" scheduled task

Paste this over the task's instructions in the Claude app (Scheduled → Daily Card Designer check → Edit).
It loads the tools from GitHub, so the run no longer needs Google Drive (2026-12-22).

```
Daily Card Designer run (Joseph switched the card agent on, 2026-11-24). Be quiet unless there is work.
1. Get the card tools from GitHub: if /home/user/georgialea-site/card-studio is missing, run
   git clone --depth 1 https://github.com/radiuswatch/georgialea-site /home/user/georgialea-site
   otherwise: git -C /home/user/georgialea-site pull --ff-only
   Then from /home/user/georgialea-site/card-studio:
   pip install -q anthropic "opencv-contrib-python-headless<5"
   python3 -I tools/fetch-private.py   (private example cards and PLAYBOOK from the server; never commit them)
2. python3 -I tools/dj-runner.py live --dry-run
   If "0 queued job(s)": reply only "No card orders." and stop.
3. Otherwise: env -u ANTHROPIC_BASE_URL ANTHROPIC_API_KEY="$CARD_STUDIO_API_KEY" python3 -I tools/dj-runner.py live
   ($10 hard cap per job; drafts go to Admin -> Designs for Joseph's approval). Look at each draft's night.png and
   tell Joseph in one plain line per job: customer, passed or not, cost, anything to check.
4. If any step fails (tools, network, API refused), say which step and the error in one or two plain lines and send
   a push notification. (The portal also emails Joseph when a paid job waits more than a day.)
Rules: never email customers, never publish a card, never print or store the key, don't change DJ_AGENTS_ON or this task.
```
