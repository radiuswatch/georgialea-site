# merge.py creators.json creator-store.json -> writes *.new (adds Cat Lovers: creator, media, 2 books, 2 posters; never touches other entries)
# Needs up/ids.json (media IDs) and up/media/<id>.<ext> for sizes. Refuses to run twice (asserts the ids are new).
import json, sys, os
from books import BOOKS
ids = json.load(open('up/ids.json')); now = '2026-12-03T10:00:00+00:00'
cf, sf = sys.argv[1], sys.argv[2]; C = json.load(open(cf)); S = json.load(open(sf))
assert 'catlovers' not in C['creators']
no = max(v.get('no', 0) for v in C['media'].values())
def med(mid, name, ext, kind, tags):
    global no; no += 1; assert mid not in C['media']
    C['media'][mid] = {'id': mid, 'creator': 'catlovers', 'name': name, 'stored': mid + '.' + ext, 'kind': kind, 'tags': tags,
                       'size': os.path.getsize('up/media/%s.%s' % (mid, ext)), 'added': now, 'no': no}
med(ids['avatar'], 'catlovers-profile-photo.jpg', 'jpg', 'image', 'profile photo, logo')
for b in BOOKS: med(ids[b['id']], 'catlovers-%s.pdf' % b['slug'], 'pdf', 'pdf', 'book, store, coloring')
for n in (1, 2): med(ids['clposter%d' % n], 'catlovers-poster-%d.pdf' % n, 'pdf', 'pdf', 'poster, store')
C['creators']['catlovers'] = {'ig': '', 'tt': '', 'clipnow_code': '', 'checkout': '', 'linkpage': 'https://appplanetusa.com/catlovers/', 'clipnow_link': '', 'stats': [],
 'affiliates': 'Later: printed books on Amazon KDP; posters and merch through print on demand.', 'id': 'catlovers', 'name': 'Cat Lovers',
 'niche': 'Cat coloring books & posters', 'usp': 'Kittens for kids, mandalas for grown-ups', 'ig_idea': '', 'photo': ids['avatar'],
 'product_name': BOOKS[0]['title'] + ': ' + BOOKS[0]['sub'], 'product_price': '$9.99', 'product_file': ids['catlovers1'], 'email': ''}
for k, b in enumerate(BOOKS):
    i = b['id']; assert i not in S['items']
    S['items'][i] = {'id': i, 'creator': 'catlovers', 'type': 'pdf', 'name': b['title'], 'sub': b['sub'], 'price': '$9.99', 'file': ids[i], 'url': '', 'btn': '', 'amazon': '',
     'bullets': ['40 original designs, one per page'] + b['bullets'][1:3] + ['Print at home on letter paper', '42-page PDF, instant download'],
     'released': '2026-12-03', 'on': True, 'order': k, 'cover': 'item-%s.jpg' % i, 'cats': ['coloring', 'creative'],
     'preview': ['prev-%s-%d.jpg' % (i, n) for n in range(1, 6)]}
for n, (title, sub) in enumerate([('Yarn Chase', 'Two kittens and a ball of yarn'), ('Garden Frolic', 'Three kittens playing in the flowers')], 1):
    i = 'clposter%d' % n; assert i not in S['items']
    S['items'][i] = {'id': i, 'creator': 'catlovers', 'type': 'pdf', 'name': 'Poster: ' + title, 'sub': sub, 'price': '$3.69', 'file': ids[i], 'url': '', 'btn': '', 'amazon': '',
     'bullets': ['Sharp 4096 x 4096 art, up to about 14 x 14 in', 'Plus a ready-to-print letter-size page', 'Print at home or at any photo shop', 'Instant PDF download'],
     'released': '2026-12-03', 'on': True, 'order': 10 + n, 'cover': 'item-%s.jpg' % i, 'cats': ['posters'],
     'preview': ['prev-%s-1.jpg' % i, 'prev-%s-2.jpg' % i]}
json.dump(C, open(cf + '.new', 'w'), ensure_ascii=False, indent=4); json.dump(S, open(sf + '.new', 'w'), ensure_ascii=False, indent=4)
print('ok media no up to', no)
