import json, subprocess, os, math
exec(open('lib.py').read())
TOP="BAILEY'S SAFETY TIP"; FOOT='Subscribe: @Coloryourdog'
TIPS=[('04','phone-number','a6',[("Learn your grown-up's phone number",None,0),("Say it and sing it every day",'1',3.7),("Lost? Tell a helper the number",'2',8.0),("Practice it tonight, just like Emma & Bailey!",'F',10.7)]),
('06','crossing-the-street','a7',[("Crossing the street",None,0),("Hold a grown-up's hand",'1',2.8),("Stop at the curb",'2',7.7),("Look left, look right, then left again",'3',10.5),("Then cross together",'4',18.9),("Safe and smart, just like Emma & Bailey!",'F',21.5)]),
('08','helmet','a8',[("Riding a bike or scooter?",None,0),("Put on your helmet first",'1',4.6),("Flat on your head",'2',6.8),("Buckle the strap snug",'3',9.5),("Helmet on, every ride!",'F',12.1)]),
('10','water-safety','a9',[("Water safety",None,0),("Only swim with a grown-up watching",'1',2.3),("Always swim with a buddy",'2',5.7),("Life jacket on boats",'3',7.8),("Water fun is safe fun!",'F',10.6)]),
('12','lost-in-a-store','a10',[("Lost in a store?",None,0),("Stop and stay where you are",'1',4.1),("Find a worker or a mom with kids",'2',6.5),("Tell them your grown-up's name",'3',10.1),("Stay calm, just like Emma & Bailey!",'F',12.3)]),
('14','sun-safety','a11',[("Playing outside on a sunny day?",None,0),("Wear a hat and sunscreen",'1',4.1),("Drink lots of water",'2',6.2),("Take breaks in the shade",'3',8.3),("Sun smart, just like Emma & Bailey!",'F',10.7)])]
POOL=[75,64,87,93,97,33,36,68,72,84,90,95,100]
def dur(f): return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f]))
for n,(num,slug,a,parts) in enumerate(TIPS):
    D=dur(a+'.wav')+0.9; segs=[]; k=n*2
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
    out=f'w1-{num}-safety-{slug}.mp4'
    subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','l.txt','-i',a+'.wav','-c:v','copy','-af','apad','-c:a','aac','-b:a','160k','-t','%.2f'%D,'-movflags','+faststart',out],check=True)
    print(out, '%.1f'%D, len(segs), flush=True)
print('DONE')
