cd "$(dirname "$0")"
for i in $(seq 1 120); do done=0
for f in hug listen soft; do [ -f $f-raw.mp4 ] && { done=$((done+1)); continue; }
 s=$(curl -s -H "Authorization: Bearer placeholder" https://api.hedra.com/v3/jobs/$(cat $f.job)/status)
 st=$(echo "$s" | python3 -c 'import json,sys;print(str(json.load(sys.stdin).get("status")).lower())')
 if [ "$st" = complete ] || [ "$st" = completed ] || [ "$st" = succeeded ]; then u=$(echo "$s" | python3 -c "import json,sys;print(json.load(sys.stdin)['outputs'][0]['url'])"); curl -s -o $f-raw.mp4 "$u"; echo "$f done"; done=$((done+1))
 elif [ "$st" = failed ] || [ "$st" = error ]; then echo "$f FAILED $s"; done=$((done+1)); touch $f-raw.mp4.failed; fi
done; [ $done -ge 3 ] && exit 0; sleep 30; done
