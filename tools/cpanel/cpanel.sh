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

# cp_get reads text files. UAPI refuses files over 1 MB (portal-data/creators.json passed that on 2026-12-06), so those
# are read with API 2 Fileman::viewfile (HTML-escaped text; checked byte for byte against the uploaded copy). The token
# can't use /download (403). Exits non-zero, printing nothing, if the file can't be read in full.
cp_get() { local r; r=$(curl -sS -b humans_21909=1 -m 60 -H "$(_cp_auth)" "$CP_HOST/execute/Fileman/get_file_content?dir=$1&file=$2&update_html_document_encoding=0")
  if echo "$r" | grep -q 'larger than the maximum allowed file size'; then
    curl -sS -b humans_21909=1 -m 120 -H "$(_cp_auth)" --data-urlencode "dir=$1" --data-urlencode "file=$2" \
      "$CP_HOST/json-api/cpanel?cpanel_jsonapi_apiversion=2&cpanel_jsonapi_module=Fileman&cpanel_jsonapi_func=viewfile" |
    python3 -c "
import sys,json,html
d=json.load(sys.stdin)['cpanelresult']['data'][0]
if 'iframe' in (d.get('formatting_before') or '') or 'contents' not in d: sys.exit('cp_get: viewfile gave no text for $2')
sys.stdout.write(html.unescape(d['contents']))"
  else echo "$r" | python3 -c "import sys,json;sys.stdout.write(json.load(sys.stdin)['data']['content'])"; fi; }

# cp_save: save_file_content drops the connection on files over ~1 MB, so bigger files go up through upload.mjs
# (under the target name) and are read back with cp_get and compared. Prints "saved NAME" or "FAILED NAME".
cp_save() { if [ "$(stat -c %s "$3")" -gt 900000 ]; then
    local t r; t=$(mktemp -d); cp "$3" "$t/$2"
    r=$(UPDIR="$1" NODE_USE_ENV_PROXY=1 NODE_EXTRA_CA_CERTS=/root/.ccr/ca-bundle.crt \
      node "$(dirname "${BASH_SOURCE[0]}")/upload.mjs" "$t/$2" 2>/dev/null)
    if echo "$r" | grep -q '^uploaded' && cp_get "$1" "$2" | cmp -s - "$3"; then echo "saved $2"; else echo "FAILED $2"; fi
    rm -rf "$t"; return; fi
  curl -sS -b humans_21909=1 -m 60 -H "$(_cp_auth)" --data-urlencode "dir=$1" --data-urlencode "file=$2" \
  --data-urlencode "content@$3" "$CP_HOST/execute/Fileman/save_file_content" |
  python3 -c "import sys,json;print('saved $2' if json.load(sys.stdin).get('status')==1 else 'FAILED $2')"; }

cp_upload() { local i r; for i in 1 2 3; do
  r=$(curl -sS -b humans_21909=1 -m 120 -H "$(_cp_auth)" -F "dir=$1" -F "overwrite=1" -F "file-1=@$2" "$CP_HOST/execute/Fileman/upload_files")
  echo "$r" | grep -q '"succeeded":1' && { echo "uploaded $(basename "$2")"; return 0; }; sleep $((4*i)); done
  echo "FAILED $(basename "$2"): $(echo "$r" | head -c 200)"; return 1; }

cp_mkdir() { curl -sS -b humans_21909=1 -m 30 -H "$(_cp_auth)" \
  "$CP_HOST/json-api/cpanel?cpanel_jsonapi_apiversion=2&cpanel_jsonapi_module=Fileman&cpanel_jsonapi_func=mkdir&path=$1&name=$2" |
  grep -q '"result":1' && echo "made $1/$2" || echo "mkdir failed (may already exist): $1/$2"; }
# cp_forwarder NAME : NAME@appplanetusa.com -> the mail relay (Joseph, 2026-12-03: "do it now and always" for every new creator).
# The relay (tools/mail-relay/relay.php, on the server at ~/mail-relay/) re-sends each email to the owner inbox FROM the creator
# address with the sender as Reply-To; plain forwarders lost mail from strict-DMARC senders. Prints the result.
cp_forwarder() {
  curl -sS -b humans_21909=1 -m 30 -H "$(_cp_auth)" --data-urlencode "domain=appplanetusa.com" --data-urlencode "email=$1" --data-urlencode "fwdopt=pipe" \
    --data-urlencode "pipefwd=mail-relay/relay.php" "$CP_HOST/execute/Email/add_forwarder" >/dev/null
  curl -sS -b humans_21909=1 -m 30 -H "$(_cp_auth)" "$CP_HOST/execute/Email/list_forwarders?domain=appplanetusa.com" | python3 -c "
import json,sys;d=json.load(sys.stdin)['data'];n='$1@appplanetusa.com'
print(n, 'goes through the mail relay' if any(r['dest']==n and 'relay.php' in r['forward'] for r in d) else 'NOT set up')"; }
