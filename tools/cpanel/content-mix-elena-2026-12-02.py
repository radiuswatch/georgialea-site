import json,re,random,sys,datetime
from datetime import timezone
src,out=sys.argv[1],sys.argv[2]
now=datetime.datetime.now(timezone.utc).isoformat(timespec='seconds')
d=json.load(open(src))
POOL={'elena':[4,21,24,27,32,33,34,35,44,45,48,49,50,51,52,53],'darius':[4,6,7,8,9,10,23,26,29,31,36,37,38,42,43],'zuri':[19,22,25,28,30,39,40,41,46,47]}
POOL['darius'].append(0)  # placeholder removed below
POOL['darius'].remove(0)
OPEN={'elena':['','Couples, this one is for you. ','Ten minutes tonight? ','Phones down for this one. ','Save this for later. '],
      'darius':['','Real talk. ','No hype, just a plan. ','Side hustle check. ','Save this for later. '],
      'zuri':['','Busy week? ','No gym needed. ','Twenty minutes, that is it. ','Save this for later. ']}
TAGS={'elena':['#couples #relationships #AIcreator','#relationshiptips #datenight #AIcreator','#couplegoals #lovehabits #AIcreator'],
      'darius':['#sidehustle #AItools #AIcreator','#aisidehustle #moneyhabits #AIcreator','#sidehustleideas #AItools #AIcreator'],
      'zuri':['#homeworkout #20minuteworkout #AIcreator','#noequipment #fitness #AIcreator','#20minutedays #homeworkout #AIcreator']}
LINE={'elena':'Elena is an AI-generated creator.','darius':'Darius is an AI-generated creator. No income promises; results vary.','zuri':'Zuri is an AI-generated creator. General fitness information, not medical advice.'}
byno={(m['creator'],m['no']):m for m in d['media'].values()}
CAPS=json.load(open('caps-new.json'))
def base(mid):
    nm=d['media'][mid]['name']
    if nm in CAPS: return CAPS[nm],'product'
    ps=[p for p in d['posts'].values() if mid in p.get('media',[]) and 'run' not in (p.get('note') or '') and p['caption'].strip() not in ('','#ad')]
    ps.sort(key=lambda p:p['created']); p=ps[-1]
    return p['caption'].replace('Not therapy or counseling.','For everyday connection between partners.'), p['type']
def vary(cap,typ,c,k):
    lines=[l for l in cap.split('\n') if not (l.strip().startswith('#') and not l.strip().startswith('#ad'))]
    body='\n'.join(lines).rstrip()
    if typ!='content' and body.startswith('#ad '): body='#ad '+OPEN[c][k%5]+body[4:]
    if 'AI-generated creator' not in body: body+='\n'+LINE[c]
    return body+'\n'+TAGS[c][k%3]
def check(p):
    c=p['caption'];t=p['type'];bad=[]
    if t!='content' and not c.lstrip().lower().startswith('#ad'): bad.append('#ad')
    if re.search(r'\b(therapist|therapy|diagnos\w*|licensed (counselor|coach)|financial advi[cs]e|certified (trainer|nutritionist)|dietitian)\b',c,re.I): bad.append('credentials')
    if re.search(r"\b(i|we)\s+(just\s+)?(made|make|earned|earn|cleared|pulled in)\b[^.!?]{0,40}(\$|\d+k\b|money|income)|\$\s?\d[\d,.]*k?\s*(a|per|/|every)\s*(day|week|month|hour)|passive income|get rich|quit (my|your) (9.to.5|job)|guaranteed (income|money|returns?)|financial freedom in",c,re.I): bad.append('income')
    if re.search(r'\b(lose|lost|drop|dropped)\s+\d+\s*(lbs?|pounds|kg|kilos)|\bburns?\s+(belly\s+)?fat|\bmelts?\s+fat|\bcures?\b|\bdetox\b|\bweight[- ]loss\b',c,re.I): bad.append('weight')
    if t=='clipnow' and re.search(r'\$\s?\d',c): bad.append('price')
    if len(c)>2200: bad.append('long')
    return bad
rng=random.Random(20261202); changed=0; fails=[]; uses={}
for c,nos in [('elena',POOL['elena'])]:
    mids=[byno[(c,n)]['id'] for n in nos]
    posts=sorted([p for p in d['posts'].values() if p['creator']==c and '30-day run' in (p.get('note') or '') and p['status']=='approved'],key=lambda p:(p['date'],p['time']))
    queue=[]; lastday=None; today=set(); k=0
    for p in posts:
        if p['date']!=lastday: today=set(); lastday=p['date']
        if not queue: queue=mids[:]; rng.shuffle(queue)
        j=next((i for i,m in enumerate(queue) if m not in today),0); mid=queue.pop(j); today.add(mid)
        cap,typ=base(mid)
        p['media']=[mid]; p['type']=typ; p['caption']=vary(cap,typ,c,k); k+=1
        p['note']=p['note'].replace('Book ad, 30-day run','Content mix, 30-day run')
        p['log'].append({'at':now,'what':'content mix: now %s (new Elena ads added to her rotation)'%d['media'][mid]['name']})
        b=check(p)
        if b: fails.append((c,p['date'],p['time'],d['media'][mid]['name'],b))
        uses[(c,d['media'][mid]['name'])]=uses.get((c,d['media'][mid]['name']),0)+1; changed+=1
print('changed',changed,'rules failures',fails)
for c in POOL: print(c,{n:v for (cc,n),v in sorted(uses.items()) if cc==c})
json.dump(d,open(out,'w'),ensure_ascii=False,indent=1)
