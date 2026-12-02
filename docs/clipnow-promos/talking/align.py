import json,re,subprocess,sys
T={'hug':"Here's a habit that takes twenty seconds. When you see your partner at the end of the day, hug them. Not a quick pat. A real, twenty-second hug. It sounds small. That's the point. The happiest couples I know don't do grand gestures every week. They do small things, every day. That's what my 30-Day Couples Connection Workbook is: one question and one small habit a day. Ten minutes, together. The link is in my bio.",
'listen':"Before you answer your partner's problem, ask one question: Do you want advice, or just a listener? Most fights aren't about the dishes or the bills. They're about not feeling heard. So listen for five minutes without interrupting. Then say back what you heard. It changes the whole conversation. There's a week of habits like this in my 30-Day Couples Connection Workbook. The link is in my bio.",
'soft':"Instead of, \"You never help,\" try this: \"I feel overwhelmed about the dishes, and I need us to split them.\" Feeling. The situation. What you need. No always. No never. And if voices rise, agree on a pause word. Take twenty minutes apart, then come back and finish. These are the tools for hard talks in my 30-Day Couples Connection Workbook. The link is in my bio."}
for f in sys.argv[1:]:
    wav=f+'-t.wav'
    L=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',wav]))
    log=subprocess.run(['ffmpeg','-nostdin','-i',wav,'-af','silencedetect=n=-38dB:d=0.18','-f','null','-'],capture_output=True,text=True).stderr
    ss=[float(x) for x in re.findall(r'silence_start: ([\d.]+)',log)]; se=[float(x) for x in re.findall(r'silence_end: ([\d.]+)',log)]
    sil=list(zip(ss,se+[L]*(len(ss)-len(se))))
    speech=[];t=0
    for a,b in sil:
        if a>t+0.05: speech.append((t,a))
        t=b
    if t<L-0.05: speech.append((t,L))
    words=T[f].split(); wts=[len(w)+1.5 for w in words]; tot=sum(wts); V=sum(b-a for a,b in speech)
    # map cumulative voiced time to real time
    def real(v):
        for a,b in speech:
            if v<=b-a+1e-9: return a+v
            v-=b-a
        return speech[-1][1]
    out=[];c=0
    for w,wt in zip(words,wts):
        s=real(c/tot*V); c+=wt; e=real(c/tot*V); out.append((w,round(s,2),round(e,2)))
    json.dump(out,open(f+'-words.json','w')); print(f,len(speech),'speech chunks',len(words),'words',round(L,2))
    # snap sentence boundaries to pauses
    starts=[a for a,b in speech]; ends=[b for a,b in speech]
    sent=[];cur=[]
    for i,(w,s,e) in enumerate(out):
        cur.append(i)
        if re.search(r'[.?!:,]"?$',w): sent.append(cur);cur=[]
    if cur: sent.append(cur)
    bounds=[(out[g[0]][1],out[g[-1]][2]) for g in sent]
    used=set(); snapped=[]
    for (s,e) in bounds:
        ce=min(ends,key=lambda x:abs(x-e)); cs=min(starts,key=lambda x:abs(x-s))
        snapped.append((cs if abs(cs-s)<0.9 else s, ce if abs(ce-e)<0.9 else e))
    new=[]
    for g,(s,e) in zip(sent,snapped):
        ws=[len(out[i][0])+1.5 for i in g]; tt=sum(ws); c=0
        for i,wt in zip(g,ws):
            a=s+(e-s)*c/tt; c+=wt; new.append((out[i][0],round(a,2),round(s+(e-s)*c/tt,2)))
    json.dump(new,open(f+'-words.json','w'))
