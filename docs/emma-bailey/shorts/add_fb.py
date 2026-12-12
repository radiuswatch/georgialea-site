# Add a Dog Lovers Facebook Page copy of every upcoming YouTube-only Emma & Bailey Short.
# python3 add_fb.py creators.json -> writes creators.json.new and prints what it added.
# Joseph 2026-12-12: "add Emma Facebook to the postings if we haven't been doing it" / "Use the Dog Lovers Facebook page".
# Same media, date, time and caption as the YouTube post; status approved so the portal agent schedules it with Upload-Post.
import json, sys, secrets, datetime
cf = sys.argv[1]
C = json.load(open(cf))
now = datetime.datetime.now(datetime.timezone.utc)
stamp = now.isoformat(timespec='seconds')
today = (now - datetime.timedelta(hours=5)).date().isoformat()   # Eastern date
KIDS = ('Emma & Bailey Shorts', "Bailey's Safety Song", 'Shorts Factory:')
have = {(p['date'], p['time'], tuple(p.get('media', []))) for p in C['posts'].values()
        if p.get('creator') == 'doglovers' and 'fb' in p.get('platforms', [])}
added = 0
for p in sorted(list(C['posts'].values()), key=lambda p: (p['date'], p['time'])):
    if (p.get('creator') != 'doglovers' or p.get('platforms') != ['yt'] or p.get('status') not in ('approved', 'scheduled')
            or p['date'] < today or not p.get('note', '').startswith(KIDS)):
        continue
    key = (p['date'], p['time'], tuple(p.get('media', [])))
    if key in have:
        continue
    pid = secrets.token_hex(5)
    C['posts'][pid] = {'id': pid, 'creator': 'doglovers', 'date': p['date'], 'time': p['time'], 'platforms': ['fb'], 'type': 'content',
        'caption': p['caption'], 'media': list(p['media']), 'ai_label': True, 'yt_no_ai': True,
        'note': 'Facebook copy of ' + p['id'] + ': ' + p['note'], 'status': 'approved', 'created': stamp,
        'log': [{'at': stamp, 'what': 'created'},
                {'at': stamp, 'what': 'approved (Joseph 2026-12-12: "Use the Dog Lovers Facebook page")'}]}
    have.add(key); added += 1
    print(p['date'], p['time'], p['note'][:70])
print('added', added)
json.dump(C, open(cf + '.new', 'w'), ensure_ascii=False, indent=4)
