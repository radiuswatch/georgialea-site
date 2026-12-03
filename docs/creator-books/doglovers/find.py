# Find result URLs by probing timestamps (hf_20261203_HHMMSS_<job>.png). Batches are ~12 jobs submitted together.
import subprocess,sys,concurrent.futures as cf,os
B='https://d8j0ntlcm91z4.cloudfront.net/user_3FpkgcX2ClS1uZpslnzuCqE4l4r/hf_20261203_'
ids=[l.split() for l in open('ids.tsv')]
order=[i for i,_ in ids]; jid=dict(ids)
def hms(s): return int(s[:2])*3600+int(s[2:4])*60+int(s[4:])
def fmt(t): return '%02d%02d%02d'%(t//3600,t%3600//60,t%60)
def ok(i,t):
    r=subprocess.run(['curl','-s','-o','/dev/null','-w','%{http_code}','-I',B+fmt(t)+'_'+jid[i]+'.png'],capture_output=True,text=True).stdout
    return r=='200'
todo=[i for i in order if not os.path.exists('raw/%s.png'%i) or os.path.getsize('raw/%s.png'%i)==0]
start=hms(sys.argv[1]); found={}
# batches of 12 in submission order
groups=[todo[k:k+12] for k in range(0,len(todo),12)]
t0=start
for g in groups:
    first=g[0]; hit=None
    with cf.ThreadPoolExecutor(48) as ex:
        for lo in range(t0,t0+1800,96):
            ts=list(range(lo,lo+96)); res=list(ex.map(lambda t:ok(first,t),ts))
            if any(res): hit=ts[res.index(True)]; break
    if hit is None: print('NOTFOUND',first); continue
    found[first]=hit
    with cf.ThreadPoolExecutor(48) as ex:
        for i in g[1:]:
            cand=list(range(hit-6,hit+7)); res=list(ex.map(lambda t:ok(i,t),cand))
            if any(res): found[i]=cand[res.index(True)]
            else: print('miss',i)
    t0=hit-10
    print('batch',g[0],'-',g[-1],fmt(hit),flush=True)
with open('found.txt','w') as f:
    for i,t in found.items(): f.write('%s %s\n'%(i,fmt(t)))
