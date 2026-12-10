import json, subprocess, os, math
exec(open('lib.py').read())
TOP="BAILEY'S SAFETY TIP"; FOOT='Subscribe: @Coloryourdog'
TIPS=[('16','bundle-up','b7',[("Going out in the cold?",None,0),("Hat, gloves and a warm coat",'1',3.6),("Numb fingers or toes? Come inside",'2',7.1),("Cozy and safe, just like Emma & Bailey!",'F',10.5)]),
('18','frozen-ponds','b8',[("Never walk on a frozen pond or lake",None,0),("The ice can be thinner than it looks",'1',5.4),("Stay on the shore and tell a grown-up",'2',7.9),("Safe and smart, just like Emma & Bailey!",'F',11.5)]),
('20','lights-and-candles','b9',[("Holiday lights and candles get hot",None,0),("Look, but don't touch",'1',4.5),("Let a grown-up blow out candles",'2',6.6),("Safe and bright, just like Emma & Bailey!",'F',10.8)]),
('22','hot-cocoa','b10',[("Hot cocoa can be very hot!",None,0),("Ask a grown-up to pour it",'1',6.0),("Let it cool, take tiny sips",'2',8.7),("Warm and safe, just like Emma & Bailey!",'F',13.4)]),
('24','busy-crowds','b11',[("Stores and parades get busy",None,0),("Hold your grown-up's hand or the cart",'1',5.3),("Separated? Stop and stay put",'2',8.1),("Stay close, just like Emma & Bailey!",'F',12.3)]),
('26','small-toy-pieces','b12',[("New toys can have tiny pieces",None,0),("Never put them in your mouth",'1',6.2),("Give them to a grown-up first",'2',8.2),("Safe play, just like Emma & Bailey!",'F',10.8)]),
('28','loose-dogs','b13',[("See a dog loose on the street?",None,0),("Don't chase it, don't run",'1',4.6),("Stand still like a tree",'2',7.5),("Tell a grown-up right away",'3',10.1),("Calm and safe, just like Emma & Bailey!",'F',12.2)])]
POOL=[75,64,87,93,97,33,36,68,72,84,90,95,100]
def dur(f): return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f]))
for n,(num,slug,a,parts) in enumerate(TIPS):
    D=dur(a+'.wav')+0.9; segs=[]; k=n*2+5
    for j,(txt,nb,t0) in enumerate(parts):
        t1=parts[j+1][2] if j+1<len(parts) else D
        card(f'c{j}',TOP,txt,None if nb in (None,'F') else nb,FOOT if nb=='F' else None)
        pieces=max(1,math.ceil((t1-t0)/4.0)); 
        for p in range(pieces):
            segs.append((f'c{j}.png',(t1-t0)/pieces,POOL[k%len(POOL)])); k+=1
    L=[]
    for i,(png,du,st) in enumerate(segs):
        subprocess.run(['ffmpeg','-v','error','-y','-ss',str(st),'-t','%.3f'%du,'-i',os.path.expanduser('~/ytad/trailer.mp4'),'-i',png,'-filter_complex','[0:v]scale=1080:1920,setsar=1,fps=24[v];[v][1:v]overlay=0:0','-an','-c:v','libx264','-crf','19','-preset','fast','-pix_fmt','yuv420p',f's{i}.mp4'],check=True); L.append(f"file 's{i}.mp4'")
    open('l.txt','w').write('\n'.join(L)+'\n')
    out=f'w2-{num}-safety-{slug}.mp4'
    subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','l.txt','-i',a+'.wav','-c:v','copy','-af','apad','-c:a','aac','-b:a','160k','-t','%.2f'%D,'-movflags','+faststart',out],check=True)
    print(out, '%.1f'%D, len(segs), flush=True)
print('DONE')
