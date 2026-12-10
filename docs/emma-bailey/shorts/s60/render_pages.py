import json, re, subprocess, sys, os
S='/tmp/claude-0/s/845978482072/scratchpad'; SH='/home/user/georgialea-site/docs/emma-bailey/shorts'
SPEC=json.load(open(f'{SH}/spec-15-60.json')); norm=lambda w: re.sub(r'[^a-z]','',w.lower())
os.makedirs(f'{S}/pages60',exist_ok=True)
for d in map(int,sys.argv[1:]):
    i=[s['day'] for s in SPEC].index(d); s=SPEC[i]; n=2*i
    W=json.load(open(f'{S}/pv/c{n}.json')); ws=[norm(x['w']) for x in W]
    def at(word,start=0,last=False):
        idx=[k for k in range(start,len(ws)) if ws[k]==word]
        return (idx[-1] if last else idx[0]) if idx else None
    kl=at('lets'); kb=at('blue',kl or 0); kg=at('green',kb or 0); kh=at('happy',kg or 0); kn=at('now',kh or 0); ku=at('get',kn or 0,last=True)
    dur=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'{S}/pv/c{n}.wav']))
    if None in (kl,kb,kg,kh,kn,ku): print('MISSING',d,kl,kb,kg,kh,kn,ku,' '.join(ws)); continue
    T=[W[kl]['s']+0.3,W[kb]['s'],W[kg]['s'],W[kh]['s']]
    slug=re.sub(r'[^a-z0-9]+','-',s['h2'].lower()).strip('-')[:40]
    out=f'{S}/pages60/s{2*d-1:03d}-page-{slug}.mp4'
    subprocess.run(['python3',f'{SH}/page_short.py',f'{S}/ac60/{d}',f'{S}/pv/c{n}.wav',out,s['h1'],s['h2'],','.join('%.2f'%t for t in T),'%.2f'%W[kn]['s'],'%.2f'%W[ku]['s'],'%.2f'%(dur+1.0)],check=True,stdin=subprocess.DEVNULL)
    print(os.path.basename(out),'%.1f'%(dur+1),flush=True)
