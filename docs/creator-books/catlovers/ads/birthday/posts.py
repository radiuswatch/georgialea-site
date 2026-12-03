# posts.py creators.json <media id> <size> -> creators.json.new : the cat birthday ad on Cat Lovers TikTok,
# Dec 3-8 at 12:00 ET (one a day; the cat slideshows run at 18:30/20:00). Approved: Joseph's "Go 993" for this ad (2026-12-03).
# The video file goes to portal-data/creators/<id>.mp4 and its first frame to portal-data/creators/<id>.poster.jpg.
import json, sys, secrets, re
cf, mid, size = sys.argv[1], sys.argv[2], int(sys.argv[3]); C = json.load(open(cf)); now = '2026-12-03T15:00:00+00:00'
AI = 'AI-generated ad: the people and the cat are AI. Downloadable PDF only, nothing printed or shipped.'
TAGS = ['#catsoftiktok #birthdaygift #coloringbook', '#catlover #personalizedgift #giftideas', '#orangecat #kidsbirthday #coloring',
        '#catsoftiktok #giftsforkids #christmasgift', '#catdad #coloringbook #giftidea', '#catlovers #petportrait #birthdayparty']
OPEN = ["Jayden has a best friend. Her name is Mango 🐱🧡",
        "Dad took a few photos of Jayden and Mango… 📸",
        "His name on the cover. Mango on every page 🎂",
        "The whole party colored them both 🖍️",
        "Turn your cat into a coloring book 🐾",
        "The birthday gift he gasped at 🥹"]
bad = re.compile(r'therapy|financial advice|detox|cure|weight.loss|guarantee|\$\d', re.I)
assert mid not in C['media']; no = max(v.get('no', 0) for v in C['media'].values()) + 1
C['media'][mid] = {'id': mid, 'creator': 'catlovers', 'name': 'catlovers-birthday-ad-60s.mp4', 'stored': mid + '.mp4', 'kind': 'video',
                   'tags': 'ad, birthday, personalized coloring book, tiktok', 'size': size, 'added': now, 'no': no}
new = []
for k in range(6):
    cap = '#ad ' + OPEN[k] + '\nYour orders are always in My orders.\nThe link is in my bio. ' + TAGS[k] + '\n' + AI
    assert 'The link is in my bio' in cap and not bad.search(cap)
    pid = secrets.token_hex(5); day = '2026-12-%02d' % (3 + k)
    C['posts'][pid] = {'id': pid, 'creator': 'catlovers', 'date': day, 'time': '12:00', 'platforms': ['tt'], 'type': 'product',
      'caption': cap, 'media': [mid], 'ai_label': True, 'note': 'Cat birthday 60 s ad, day %d of 6 (12:00 ET).' % (k + 1),
      'status': 'approved', 'created': now,
      'log': [{'at': now, 'what': 'created'}, {'at': now, 'what': 'approved (Joseph 2026-12-03: "Go 993" for the cat birthday ad)'}]}
    new.append(pid)
json.dump(C, open(cf + '.new', 'w'), ensure_ascii=False, indent=4); print(len(new), 'posts', new)
