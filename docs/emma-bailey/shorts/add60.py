# Add a built set of Emma & Bailey Shorts (days 15-60) to the portal as approved YouTube posts.
# python3 add60.py creators.json VIDEODIR -> writes creators.json.new, VIDEODIR/up/<mid>.mp4
# Joseph 2026-12-10: "Go 145 schedule each set after your checks". 12:00 ET page, 17:00 ET safety, made for kids.
import json, sys, secrets, datetime, os, re, shutil
cf, vd = sys.argv[1], sys.argv[2]
C = json.load(open(cf)); SPEC = {s['day']: s for s in json.load(open(os.path.join(os.path.dirname(__file__), 'spec-15-60.json')))}
now = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')
no = max(v.get('no', 0) for v in C['media'].values()); os.makedirs(f'{vd}/up', exist_ok=True)
for fn in sorted(f for f in os.listdir(vd) if re.match(r's\d{3}-', f)):
    num = int(fn[1:4]); day = (num + 1) // 2; s = SPEC[day]; date = s['date']; no += 1
    mid = secrets.token_hex(5); shutil.copy(f'{vd}/{fn}', f'{vd}/up/{mid}.mp4')
    C['media'][mid] = {'id': mid, 'creator': 'doglovers', 'name': fn, 'stored': mid + '.mp4', 'kind': 'video', 'tags': 'emma & bailey, shorts, kids',
                       'size': os.path.getsize(f'{vd}/up/{mid}.mp4'), 'added': now, 'no': no}
    if date <= '2026-12-25': em, tag = '🎄🖍️', '#christmascoloring'
    elif date <= '2027-01-02': em, tag = '🎉🖍️', '#newyearcoloring'
    else: em, tag = '🖍️', '#coloringpages'
    if num % 2:
        book = 'Get The Magic Book' if s['h1'].startswith(('Magic Page', 'Story page')) else 'Get the coloring book'
        title = s['h1'] if s['h1'].startswith('Magic Page') else f"{s['h1']}, {s['h2']}" if not s['h1'].startswith('Story') else f"The Magic Book, {s['h2']}"
        cap = (f"Page of the Day: {title} {em}\nWatch the page fill with color, then grab your crayons and color it with Emma and Bailey!\n"
               f"{book}: www.doglovers.space\nAI-assisted art.\n#shorts {tag} #coloringforkids #emmaandbailey")
        pl, tm = 'PLLJezY3O24-U', '12:00'
    else:
        tip = ' '.join(p[0] for p in s['tip_parts'][:-1])
        cap = (f"Bailey's Safety Tip: {s['tip_title']} 🐾\n{tip}\nWatch together with a grown-up!\nSubscribe: youtube.com/@Coloryourdog\nAI-animated.\n#shorts #kidssafety #emmaandbailey #safetytips")
        pl, tm = 'PLfgirreG8XfM', '17:00'
    pid = secrets.token_hex(5)
    C['posts'][pid] = {'id': pid, 'creator': 'doglovers', 'date': date, 'time': tm, 'platforms': ['yt'], 'type': 'content', 'caption': cap, 'media': [mid],
        'ai_label': True, 'yt_playlist': pl, 'yt_kids': True, 'note': f'Emma & Bailey Shorts #{num:02d} ({fn}), made for kids.', 'status': 'approved', 'created': now,
        'log': [{'at': now, 'what': 'created'}, {'at': now, 'what': 'approved (Joseph 2026-12-10: "Go 145 schedule each set after your checks")'}]}
    print(f'#{num}', date, tm, cap.split('\n')[0])
json.dump(C, open(cf + '.new', 'w'), ensure_ascii=False, indent=4)
