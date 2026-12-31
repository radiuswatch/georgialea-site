#!/usr/bin/env bash
# Producer client for the Emma and Bailey movie orders (doglovers.space/movie/admin/api.php).
# Needs MOVIE_ADMIN_KEY (the server's movie-orders/admin.key; keep it in the environment, never in git).
# MOVIE_SITE overrides the site (local test: http://127.0.0.1:8090).
#   producer.sh list [status]            orders, newest first
#   producer.sh order KEY                one order (JSON)
#   producer.sh photo KEY OUT.jpg        download the child's photo
#   producer.sh preview-real KEY FILE nomail  post the Real movie preview first (no email)
#   producer.sh preview KEY FILE [nomail] then the Cartoon preview (jpg/png/mp4); emails the customer unless "nomail".
#                                        The page shows both and the parent picks a style when buying (order.style).
#   producer.sh gift KEY coloring|poster FILE  attach a free gift (coloring book PDF / poster PDF, jpg or png: a picture is turned into a PDF) before deliver;
#                                        no email; it goes out with the movie when Joseph approves
#   producer.sh deliver KEY FILE         post the finished movie (mp4); status -> awaiting_approval, emails the OWNER
#                                        a review link (Joseph approves each movie before it goes out, 2026-12-19)
#   producer.sh approve KEY              owner approved (only when Joseph says so): delivered + email to the customer
#   producer.sh list redo_requested      movies Joseph sent back; his notes are in the order's "redo" list
#   producer.sh status KEY STATUS [note] new|preview_ready|paid|in_production|awaiting_approval|redo_requested|delivered|cancelled
set -euo pipefail
SITE="${MOVIE_SITE:-https://doglovers.space/movie}"; API="$SITE/admin/api.php"
# humans_21909=1: the host's bot check (a JS cookie page) blocks plain curl without it.
: "${MOVIE_ADMIN_KEY:?set MOVIE_ADMIN_KEY}"
H=(-b humans_21909=1 -H "X-Admin-Key: $MOVIE_ADMIN_KEY" -sS --fail-with-body -m 600)
cmd="${1:-}"; shift || true
case "$cmd" in
  list)    curl "${H[@]}" "$API?a=list${1:+&status=$1}" ;;
  order)   curl "${H[@]}" "$API?a=order&k=$1" ;;
  photo)   curl "${H[@]}" "$API?a=photo&k=$1" -o "$2" && echo "saved $2" ;;
  preview|preview-real|deliver)
           kind=preview; [ "$cmd" = deliver ] && kind=movie; [ "$cmd" = preview-real ] && kind=preview_real
           notify=1; [ "${3:-}" = nomail ] && notify=0
           curl "${H[@]}" -F a=upload --form-string "k=$1" -F "kind=$kind" -F "notify=$notify" -F "file=@$2" "$API" ;;
  gift)    case "$2" in coloring|poster) ;; *) echo "gift kind must be coloring or poster"; exit 1 ;; esac
           f="$3"
           case "$f" in *.pdf|*.PDF) ;; *)   # gifts are PDF downloads (Joseph, 2026-12-31): a poster picture becomes a one-page PDF
             pdf="$(mktemp --suffix=.pdf)"; python3 -c "import sys;from PIL import Image;Image.open(sys.argv[1]).convert('RGB').save(sys.argv[2],'PDF',resolution=300)" "$f" "$pdf" || exit 1
             set -- "$1" "$2" "$pdf" ;; esac
           curl "${H[@]}" -F a=upload --form-string "k=$1" -F "kind=$2" -F notify=0 -F "file=@$3" "$API" ;;
  approve) curl "${H[@]}" -F a=approve --form-string "k=$1" "$API" ;;
  status)  curl "${H[@]}" -F a=status --form-string "k=$1" --form-string "status=$2" --form-string "note=${3:-}" "$API" ;;
  *) sed -n '2,19p' "$0"; exit 1 ;;
esac
echo
