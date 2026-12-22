# Card Studio: the Card Designer agent's tools

The Card Designer (a Claude Managed Agent) designs digital business cards for paid orders in App Planet's
Admin → Designs. Every draft waits for Joseph's Approve. Moved here from the Drive bundles on 2026-12-22 so a fresh
cloud machine can run it without Google Drive.

## Run it (daily scheduled task, or by hand)
From this folder, in the clipnow.vip environment (it has CPANEL_USER / CPANEL_TOKEN and CARD_STUDIO_API_KEY):

    pip install anthropic "opencv-contrib-python-headless<5"
    python3 -I tools/fetch-private.py                 # private files from the server (each fresh machine)
    python3 -I tools/dj-runner.py live --dry-run      # what is waiting
    env -u ANTHROPIC_BASE_URL ANTHROPIC_API_KEY="$CARD_STUDIO_API_KEY" python3 -I tools/dj-runner.py live

Never print, export or save the API key (PLAYBOOK 55). $10 cap per job.

## What is where
- `tools/dj-runner.py`: takes queued card jobs from the portal, runs the agent, pushes the draft back for review.
- `tools/dj-pull.py` / `dj-push.py`: pull a job / push a finished draft (also for jobs Joseph takes over).
- `tools/add-day-night.py`, `add-home-sheet.py`, `photo-fix.py`: tools the agent uses inside its sandbox.
- `agents/`: the agent's instructions, the Rules Checker rubric and the agent ids (`managed-agents.json`, no secrets).
- Private, on the server only: `/home1/thrypjmy/portal-data/card-studio-private.tar.gz` (PLAYBOOK.md, example cards,
  art templates, private.json). To update it, rebuild that tar.gz and upload it there.

## Stuck-order alarm
`portal/design-alarm.php` (server cron, hourly) emails Joseph when a paid design job has waited more than 24 hours,
and Admin → Designs shows a red notice, so a broken run is noticed within a day.

## Network note (2026-12-22)
The card designer's agent service refuses requests from cloud sessions with limited network access
("Requests sent from a sandbox with restricted network access are not allowed"). Joseph approved full
network access for the `clipnow.vip` environment on 2026-12-22, and earlier turned on "Allow API keys and
sign-ins from other organizations" in claude.ai Settings > Capabilities, so the card key (from the separate
developer account) is accepted.
