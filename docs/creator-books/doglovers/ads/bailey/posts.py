# posts.py creators.json <media id> <size> [first hour, default 8] -> creators.json.new : the Bailey ad on Dog Lovers TikTok every hour for 12 hours
# (Joseph 2026-12-03: "post every hr for 12 hrs straight", "Starting at 8:am today"), 08:00-19:00 ET, approved;
# if the ad is ready too late for 08:00, pass 9 to run 09:00-20:00 (Joseph: "Yes add the 8pm post").
# Captions differ each hour to soften duplicate-repost penalties. The video file goes to portal-data/creators/<id>.mp4
# and its first frame to portal-data/creators/<id>.poster.jpg.
import json, sys, secrets, re
cf, mid, size = sys.argv[1], sys.argv[2], int(sys.argv[3]); H0 = int(sys.argv[4]) if len(sys.argv) > 4 else 8; C = json.load(open(cf)); now = '2026-12-03T10:40:00+00:00'
AI = 'AI-generated ad starring our real dog Bailey (AI-animated from her photo); the people are AI. Downloadable PDF only, nothing printed or shipped.'
TAGS = ['#dogsoftiktok #cavapoo #giftideas', '#doglover #coloringbook #personalizedgift', '#cavapoo #dogmom #christmasgift',
        '#dogsoftiktok #giftsforkids #coloring', '#doglovers #petportrait #giftidea', '#cavapoosoftiktok #dogmom #coloringbook']
OPEN = ["Bailey isn't just a dog. She's family 🐶💛",
        "Your dog on every page of a coloring book 🎨",
        "The gift that made her gasp 🥹",
        "Send a few photos of your dog, get a coloring book of them 🐾",
        "Bailey on every page. Her name on the cover 💛",
        "Now they color Bailey together 🖍️",
        "A personalized coloring book starring your dog 🐶",
        "Mom picked her favorite photos of Bailey… 📸",
        "Ready to download, then print at home 🖨️",
        "The best part? Her face when she saw the cover 😭",
        "Turn your dog into a coloring book 🐾",
        "Every dog deserves their own coloring book 💛"]
bad = re.compile(r'therapy|financial advice|detox|cure|weight.loss|guarantee|\$\d', re.I)
assert mid not in C['media']; no = max(v.get('no', 0) for v in C['media'].values()) + 1
C['media'][mid] = {'id': mid, 'creator': 'doglovers', 'name': 'doglovers-bailey-ad-60s.mp4', 'stored': mid + '.mp4', 'kind': 'video',
                   'tags': 'ad, bailey, personalized coloring book, tiktok', 'size': size, 'added': now, 'no': no}
new = []
for k in range(12):
    cap = '#ad ' + OPEN[k] + '\nYour orders are always in My orders.\nThe link is in my bio. ' + TAGS[k % len(TAGS)] + '\n' + AI
    assert 'The link is in my bio' in cap and not bad.search(cap)
    pid = secrets.token_hex(5)
    C['posts'][pid] = {'id': pid, 'creator': 'doglovers', 'date': '2026-12-03', 'time': '%02d:00' % (H0 + k), 'platforms': ['tt'], 'type': 'product',
      'caption': cap, 'media': [mid], 'ai_label': True, 'note': 'Bailey 60 s ad, hourly run %d of 12 (Dec 3, from %02d:00 ET).' % (k + 1, H0),
      'status': 'approved', 'created': now,
      'log': [{'at': now, 'what': 'created'}, {'at': now, 'what': 'approved (Joseph 2026-12-03: "post every hr for 12 hrs straight", "Starting at 8:am today")'}]}
    new.append(pid)
json.dump(C, open(cf + '.new', 'w'), ensure_ascii=False, indent=4); print(len(new), 'posts', new)
