# merge.py creators.json creator-store.json -> writes *.new (adds Dog Lovers; never touches other entries)
import json,sys
from books import BOOKS
ids=json.load(open('up/ids.json')); now='2026-12-03T00:45:00+00:00'
cf,sf=sys.argv[1],sys.argv[2]; C=json.load(open(cf)); S=json.load(open(sf))
assert 'doglovers' not in C['creators']
no=max(v.get('no',0) for v in C['media'].values())
def med(mid,name,ext,kind,tags,size):
    global no; no+=1; C['media'][mid]={'id':mid,'creator':'doglovers','name':name,'stored':mid+'.'+ext,'kind':kind,'tags':tags,'size':size,'added':now,'no':no}
import os
med(ids['avatar'],'doglovers-profile-photo.jpg','jpg','image','profile photo, logo',os.path.getsize('up/media/%s.jpg'%ids['avatar']))
for b in BOOKS: med(ids[b['id']],'doglovers-%s.pdf'%b['slug'],'pdf','pdf','book, store, coloring',os.path.getsize('up/media/%s.pdf'%ids[b['id']]))
C['creators']['doglovers']={'ig':'mydoglovers220','tt':'dog.lovers476','clipnow_code':'','checkout':'','linkpage':'https://appplanetusa.com/doglovers/','clipnow_link':'','stats':[],
 'affiliates':'Later: printed books on Amazon KDP; posters and merch through print on demand.','id':'doglovers','name':'Dog Lovers','niche':'Dog coloring books & posters',
 'usp':'Color your favorite breed','ig_idea':'mydoglovers220','photo':ids['avatar'],'product_name':BOOKS[0]['title']+': '+BOOKS[0]['sub'],'product_price':'$9.99',
 'product_file':ids['doglovers1'],'email':''}
for k,b in enumerate(BOOKS):
    i=b['id']; assert i not in S['items']
    S['items'][i]={'id':i,'creator':'doglovers','type':'pdf','name':b['title'],'sub':b['sub'],'price':'$9.99','file':ids[i],'url':'','btn':'','amazon':'',
     'bullets':['40 original designs, one per page']+b['bullets'][1:3]+['Print at home on letter paper','42-page PDF, instant download'],
     'released':'2026-12-02','on':True,'order':k,'cover':'item-%s.jpg'%i,'cats':['coloring','creative'],
     'preview':['prev-%s-%d.jpg'%(i,n) for n in range(1,6)]}
json.dump(C,open(cf+'.new','w'),ensure_ascii=False,indent=4); json.dump(S,open(sf+'.new','w'),ensure_ascii=False,indent=4)
print('ok media no up to',no)
