#!/usr/bin/env bash
# Daily ad agent, step 1 (Joseph 2026-12-20): makes 15-second Emma and Bailey reels from clips we already have (no credits),
# and emails Joseph each one with Review / Approve / Redo / Skip (doglovers.space/movie/adreview.php). Nothing is posted or spent.
#   ad-agent.sh make [N]               N new reels (default 2) from hooks in ad-angles.json not made in the last 14 days
#   ad-agent.sh spec SPEC.json [REDO]  one reel from a custom plan (same fields as an angle); REDO = id of the reel it replaces
#   ad-agent.sh list [status]          reels so far (review|approved|redo|skipped|replaced|posted)
# Redo: the daily task reads list redo, writes a new SPEC from Joseph's note, runs `spec SPEC.json ID` (that marks the old one replaced).
# The admin key is read from the server (movie-orders/admin.key) through tools/cpanel when MOVIE_ADMIN_KEY is not set.
# Rule (Joseph 2026-12-21): every ad made from these reels gets the Facebook Shop Now button (call_to_action SHOP_NOW to
#   https://doglovers.space/movie/), see movie/README.md "Facebook / Instagram ads".
# Source clips: tools/movie/adsrc/ (704x1280 sample scenes, marketing samples only, no customer media).
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"; REPO="$(dirname "$(dirname "$HERE")")"
SITE="${MOVIE_SITE:-https://doglovers.space/movie}"; API="$SITE/admin/api.php"
WORK="${AD_WORK:-${TMPDIR:-/tmp}/ad-agent}"; mkdir -p "$WORK"; SRC="$HERE/adsrc"
if [ -z "${MOVIE_ADMIN_KEY:-}" ]; then
  # shellcheck disable=SC1091
  source "$REPO/tools/cpanel/cpanel.sh"
  MOVIE_ADMIN_KEY="$(cp_get /home1/thrypjmy/movie-orders admin.key | tr -d '[:space:]')"
fi
H=(-b humans_21909=1 -H "X-Admin-Key: $MOVIE_ADMIN_KEY" -sS --fail-with-body -m 600)

# build SPEC.json [REDO_OF]: makes the reel and posts it for review
build() {
  local spec="$1" redo="${2:-}" out; out="$WORK/out-$(date +%s)-$RANDOM"
  python3 "$HERE/fb-ad.py" "$SRC" "$out" "$spec"
  ffmpeg -v error -y -ss 1.2 -i "$out/reel.mp4" -frames:v 1 -vf scale=540:-2 -q:v 3 "$out/poster.jpg"
  local dur; dur=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$out/reel.mp4")
  read -r angle hook hook2 caption < <(python3 -c '
import json,sys; s=json.load(open(sys.argv[1]))
print(s.get("id","custom"), json.dumps(s["hook"]).replace(" ","\u00a0"), json.dumps(s["hook2"]).replace(" ","\u00a0"), s.get("caption","").replace("\n"," "))' "$spec")
  hook="${hook//$'\u00a0'/ }"; hook2="${hook2//$'\u00a0'/ }"
  echo "built $angle (${dur}s)"
  curl "${H[@]}" -X POST "$API" -F a=ad_new --form-string "angle=$angle" --form-string "hook=$hook" --form-string "hook2=$hook2" \
    --form-string "caption=$caption" --form-string "redo_of=$redo" -F "video=@$out/reel.mp4;type=video/mp4" -F "poster=@$out/poster.jpg;type=image/jpeg"
  echo
  if [ -n "$redo" ]; then curl "${H[@]}" -X POST "$API" -F a=ad_status --form-string "id=$redo" -F status=replaced -F "note=new version made"; echo; fi
  rm -rf "$out"
}

cmd="${1:-make}"; shift || true
case "$cmd" in
  list) curl "${H[@]}" "$API?a=ads${1:+&status=$1}" ;;
  spec) build "$1" "${2:-}" ;;
  make)
    n="${1:-2}"
    used="$(curl "${H[@]}" "$API?a=ads")"
    # the angles not made in the last 14 days come first, oldest-made next; then pick n of them
    mapfile -t specs < <(python3 - "$HERE/ad-angles.json" "$WORK" "$n" "$used" <<'PY'
import json, sys, datetime, random
bank, work, n, used = json.load(open(sys.argv[1]))['angles'], sys.argv[2], int(sys.argv[3]), json.loads(sys.argv[4]).get('ads', [])
last = {}
for a in used:
    last[a.get('angle')] = max(last.get(a.get('angle'), ''), a['created'])
cut = (datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None) - datetime.timedelta(days=14)).isoformat()
fresh = [a for a in bank if last.get(a['id'], '') < cut]
random.shuffle(fresh)
fresh.sort(key=lambda a: last.get(a['id'], ''))
pick = (fresh or sorted(bank, key=lambda a: last.get(a['id'], '')))[:n]
for a in pick:
    a = dict(a, secs=15)
    p = f"{work}/spec-{a['id']}.json"
    json.dump(a, open(p, 'w'))
    print(p)
PY
)
    for s in "${specs[@]}"; do build "$s"; done ;;
  *) sed -n 2,10p "$0"; exit 1 ;;
esac
