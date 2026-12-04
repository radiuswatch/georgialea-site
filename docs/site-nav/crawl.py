import re,sys,json,urllib.parse as up,requests,collections
from html.parser import HTMLParser
UA={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0 Safari/537.36'}
class P(HTMLParser):
    def __init__(s): super().__init__(); s.links=[]; s.forms=0; s.cur=None; s.title=''; s.intitle=False
    def handle_starttag(s,t,a):
        a=dict(a)
        if t=='a' and a.get('href'): s.cur=[a['href'],'',a.get('aria-label','') or a.get('title','')]; s.links.append(s.cur)
        if t=='form': s.forms+=1
        if t=='title': s.intitle=True
        if t=='img' and s.cur is not None: s.cur[1]+=' '+(a.get('alt') or '')
    def handle_endtag(s,t):
        if t=='a': s.cur=None
        if t=='title': s.intitle=False
    def handle_data(s,d):
        if s.cur is not None: s.cur[1]+=d
        if s.intitle: s.title+=d
def norm(u): 
    u=up.urldefrag(u)[0]; return u
roots=sys.argv[1:]
res=[]
for root in roots:
    host=up.urlparse(root).netloc; seen=set(); q=collections.deque([root]); n=0
    while q and n<400:
        u=q.popleft()
        if u in seen: continue
        seen.add(u)
        try: r=requests.get(u,headers=UA,timeout=20,allow_redirects=True)
        except Exception as e: res.append({'url':u,'err':str(e)[:80]}); continue
        n+=1
        if 'html' not in r.headers.get('content-type',''): continue
        fu=r.url
        if up.urlparse(fu).netloc!=host: res.append({'url':u,'redirect':fu}); continue
        p=P(); p.feed(r.text)
        home=False
        for h,txt,lab in p.links:
            a=up.urljoin(fu,h); pa=up.urlparse(a)
            t=(txt+' '+lab).strip().lower()
            if pa.netloc==host and pa.path in ('','/','/index.html','/index.php') : home=True
            if re.search(r'\bhome\b',t) : home=True
        res.append({'url':fu,'status':r.status_code,'title':p.title.strip()[:60],'forms':p.forms,'home':home})
        for h,_,_ in p.links:
            a=norm(up.urljoin(fu,h)); pa=up.urlparse(a)
            if pa.scheme in('http','https') and pa.netloc==host and not re.search(r'\.(pdf|jpg|jpeg|png|gif|mp4|webp|zip|svg|css|js|mp3|json|xml)$',pa.path,re.I) and 'logout' not in a and 'download' not in a.lower():
                if a not in seen: q.append(a)
json.dump(res,open('crawl.json','w'),indent=1)
for x in res:
    if x.get('status') and not x['home']: print('NOHOME', x['status'], x['forms'], x['url'], '|', x['title'])
print('pages',sum(1 for x in res if 'status' in x))
