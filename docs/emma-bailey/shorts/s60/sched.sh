# usage: bash sched.sh WEEKDIR   (videos s###-*.mp4 in WEEKDIR)
set -e; cd /home/user/georgialea-site; set -a; source tools/cpanel/cpanel.sh >/dev/null 2>&1; set +a
S=$1; D=/home1/thrypjmy/portal-data; rm -rf $S/up
cp_get $D creators.json > $S/c.json && cp $S/c.json $S/work.json && python3 docs/emma-bailey/shorts/add60.py $S/work.json $S
N=$(ls $S/up | wc -l)
(cd $S/up && UPDIR=$D/creators NODE_USE_ENV_PROXY=1 NODE_EXTRA_CA_CERTS=/root/.ccr/ca-bundle.crt node /home/user/georgialea-site/tools/cpanel/upload.mjs *.mp4 >/dev/null 2>&1)
cp_list $D/creators > $S/list.txt; ok=0; for f in $S/up/*.mp4; do b=$(basename $f); sz=$(stat -c%s $f); grep -q "$b" $S/list.txt && grep "$b" $S/list.txt | grep -q "$sz" && ok=$((ok+1)); done; echo "sizes ok: $ok/$N"
[ "$ok" = "$N" ] || { echo "UPLOAD MISMATCH, not saving"; exit 1; }
cp_get $D creators.json | cmp - $S/c.json && cp_save $D creators.json $S/work.json.new >/dev/null && cp_get $D creators.json | cmp - $S/work.json.new && echo SAVED
