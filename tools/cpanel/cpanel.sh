#!/usr/bin/env bash
# Bluehost (georgialea.com) file helper through the cPanel API.
# Uses CPANEL_USER and CPANEL_TOKEN from the cloud environment's variables.
# The API must be reached as https://cpanel.clipnow.vip (port 443); the raw
# server name on port 2083 is blocked by the session's network proxy.
#
#   source tools/cpanel.sh
#   cp_list   /home1/thrypjmy/public_html/apps
#   cp_get    /home1/thrypjmy/public_html/apps index.html  > index.html
#   cp_save   /home1/thrypjmy/public_html/apps index.html  ./index.html   # text files
#   cp_upload /home1/thrypjmy/public_html/apps/assets ./photo.jpg         # any file, replaces
#   cp_mkdir  /home1/thrypjmy/public_html newfolder
#
# Paths: web root is /home1/thrypjmy/public_html  (georgialea.com/)
#        App Planet site: public_html/apps        (georgialea.com/apps/)
#        Private, not on the web: /home1/thrypjmy/card-studio, /home1/thrypjmy/design-uploads

CP_HOST="https://cpanel.clipnow.vip"
_cp_auth() { echo "Authorization: cpanel ${CPANEL_USER}:${CPANEL_TOKEN}"; }

cp_list() { curl -sS -b humans_21909=1 -m 30 -H "$(_cp_auth)" "$CP_HOST/execute/Fileman/list_files?dir=$1&show_hidden=1" |
  python3 -c "import sys,json;[print(f['type'][0],f['size'],f['file']) for f in json.load(sys.stdin)['data']]"; }

cp_get() { curl -sS -b humans_21909=1 -m 30 -H "$(_cp_auth)" "$CP_HOST/execute/Fileman/get_file_content?dir=$1&file=$2&update_html_document_encoding=0" |
  python3 -c "import sys,json;sys.stdout.write(json.load(sys.stdin)['data']['content'])"; }

cp_save() { curl -sS -b humans_21909=1 -m 60 -H "$(_cp_auth)" --data-urlencode "dir=$1" --data-urlencode "file=$2" \
  --data-urlencode "content@$3" "$CP_HOST/execute/Fileman/save_file_content" |
  python3 -c "import sys,json;print('saved $2' if json.load(sys.stdin).get('status')==1 else 'FAILED $2')"; }

cp_upload() { local i r; for i in 1 2 3; do
  r=$(curl -sS -b humans_21909=1 -m 120 -H "$(_cp_auth)" -F "dir=$1" -F "overwrite=1" -F "file-1=@$2" "$CP_HOST/execute/Fileman/upload_files")
  echo "$r" | grep -q '"succeeded":1' && { echo "uploaded $(basename "$2")"; return 0; }; sleep $((4*i)); done
  echo "FAILED $(basename "$2"): $(echo "$r" | head -c 200)"; return 1; }

cp_mkdir() { curl -sS -b humans_21909=1 -m 30 -H "$(_cp_auth)" \
  "$CP_HOST/json-api/cpanel?cpanel_jsonapi_apiversion=2&cpanel_jsonapi_module=Fileman&cpanel_jsonapi_func=mkdir&path=$1&name=$2" |
  grep -q '"result":1' && echo "made $1/$2" || echo "mkdir failed (may already exist): $1/$2"; }
# cp_forwarder NAME : add NAME@appplanetusa.com -> the same inbox doglovers@ forwards to (Joseph, 2026-12-03: "do it now and always"
# for every new creator). The target is read from the server, never stored here. Prints whether NAME@ now forwards there.
cp_forwarder() { local t; t=$(curl -sS -b humans_21909=1 -m 30 -H "$(_cp_auth)" "$CP_HOST/execute/Email/list_forwarders?domain=appplanetusa.com" |
  python3 -c "import json,sys;d=json.load(sys.stdin)['data'];print([r['forward'] for r in d if r['dest']=='doglovers@appplanetusa.com'][0])") || return 1
  curl -sS -b humans_21909=1 -m 30 -H "$(_cp_auth)" --data-urlencode "domain=appplanetusa.com" --data-urlencode "email=$1" --data-urlencode "fwdopt=fwd" \
    --data-urlencode "fwdemail=$t" "$CP_HOST/execute/Email/add_forwarder" >/dev/null
  curl -sS -b humans_21909=1 -m 30 -H "$(_cp_auth)" "$CP_HOST/execute/Email/list_forwarders?domain=appplanetusa.com" | python3 -c "
import json,sys;d=json.load(sys.stdin)['data'];f={r['dest']:r['forward'] for r in d};n='$1@appplanetusa.com'
print(n, 'forwards to the owner inbox' if f.get(n) and f.get(n)==f.get('doglovers@appplanetusa.com') else 'NOT set up')"; }
