# Shorts Factory, last step (runs here, not in the sandbox): add finished Shorts to the portal as approved YouTube posts.
#   python3 post.py creators.json "<Joseph's words>" SPEC.json=VIDEO.mp4 [SPEC.json=VIDEO.mp4 ...]
# Writes creators.json.new and up/<media id>.mp4 next to each video (upload those to portal-data/creators, then save
# creators.json; back up first). Only run after Joseph says yes to the dates. The poster (cron) sends approved posts.
# Refuses if any day would get more than 8 YouTube posts (YouTube's daily upload limit).
# Animated Emma & Bailey = ai_label True + yt_no_ai True (the portal check needs ai_label set; yt_no_ai keeps YouTube's
# AI flag off). Made for kids. The YouTube title is the caption's first line.
import datetime, json, os, secrets, shutil, sys
cf, said = sys.argv[1], sys.argv[2]
C = json.load(open(cf)); now = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')
new_days = set()
no = max((v.get('no', 0) for v in C['media'].values()), default=0)
for pair in sys.argv[3:]:
    sp, vid = pair.split('=', 1); S = json.load(open(sp)); no += 1
    up = os.path.join(os.path.dirname(os.path.abspath(vid)), 'up'); os.makedirs(up, exist_ok=True)
    mid = secrets.token_hex(5); shutil.copy(vid, f'{up}/{mid}.mp4')
    C['media'][mid] = {'id': mid, 'creator': 'doglovers', 'name': f"{S['slug']}.mp4", 'stored': mid + '.mp4', 'kind': 'video',
                       'tags': 'emma & bailey, shorts, kids', 'size': os.path.getsize(f'{up}/{mid}.mp4'), 'added': now, 'no': no}
    cap = f"{S['yt_title']}\n{S['description']}\nWatch together with a grown-up!\nSubscribe: youtube.com/@Coloryourdog\n{S['hashtags']}"
    assert '$' not in cap, 'no prices in posts'
    pid = secrets.token_hex(5)
    C['posts'][pid] = {'id': pid, 'creator': 'doglovers', 'date': S['date'], 'time': S.get('time', '18:30'), 'platforms': ['yt'], 'type': 'content',
                       'caption': cap, 'media': [mid], 'ai_label': True, 'yt_no_ai': True, 'yt_kids': True, 'yt_playlist': S['playlist'],
                       'note': f"Shorts Factory: {S['slug']} ({S['kind']}), made for kids.", 'status': 'approved', 'created': now,
                       'log': [{'at': now, 'what': 'created by the Shorts Factory'}, {'at': now, 'what': f'approved (Joseph: "{said}")'}]}
    new_days.add(S['date'])
    print(pid, mid, S['date'], S.get('time', '18:30'), S['yt_title'])
# YouTube allows about 10 uploads a day per channel (error youtube_channel_daily_limit, 2026-12-10). Refuse to
# write anything if a day would have more than YT_DAY_MAX YouTube posts (all doglovers posts not failed/cancelled).
YT_DAY_MAX = int(os.environ.get('YT_DAY_MAX', 8)); day = {}
for p in C['posts'].values():
    if p.get('creator') == 'doglovers' and 'yt' in p.get('platforms', []) and p.get('status') in ('approved', 'scheduled', 'posted'):
        day[p['date']] = day.get(p['date'], 0) + 1
full = {d: n for d, n in day.items() if n > YT_DAY_MAX and d in new_days}
if full: sys.exit(f'Too many YouTube posts on {full} (max {YT_DAY_MAX}/day). Pick other dates; nothing written.')
json.dump(C, open(cf + '.new', 'w'), ensure_ascii=False, indent=4)
