# usage: bash merge.sh WEEKDIR  -- re-apply WEEKDIR/work.json.new additions (new media + posts) onto the live file
set -e; cd /home/user/georgialea-site; source tools/cpanel/cpanel.sh >/dev/null 2>&1
S=$1; D=/home1/thrypjmy/portal-data
for try in 1 2 3; do
  cp_get $D creators.json > $S/live.json
  python3 - $S <<'PY'
import json,sys; S=sys.argv[1]
A=json.load(open(f'{S}/c.json')); N=json.load(open(f'{S}/work.json.new')); L=json.load(open(f'{S}/live.json'))
nm=[k for k in N['media'] if k not in A['media']]; npo=[k for k in N['posts'] if k not in A['posts']]
for k in nm: assert k not in L['media']; L['media'][k]=N['media'][k]
for k in npo: assert k not in L['posts']; L['posts'][k]=N['posts'][k]
json.dump(L,open(f'{S}/live.json.new','w'),ensure_ascii=False,indent=4); print('merged',len(nm),'media',len(npo),'posts')
PY
  if cp_get $D creators.json | cmp -s - $S/live.json; then cp_save $D creators.json $S/live.json.new >/dev/null && cp_get $D creators.json | cmp - $S/live.json.new && echo SAVED && exit 0; fi
  echo "changed again, retry $try"; sleep 5
done; exit 1
