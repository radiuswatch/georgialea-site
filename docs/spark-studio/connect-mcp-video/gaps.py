import sys,wave,array
src,dst=sys.argv[1],sys.argv[2]; MAXG=0.45
w=wave.open(src); sr=w.getframerate(); n=w.getnframes(); a=array.array('h',w.readframes(n)); w.close()
win=int(sr*0.02); thr=10**(-45/20)*32768
quiet=[max(abs(x) for x in a[i:i+win])<thr for i in range(0,len(a),win)]
out=array.array('h'); i=0; cut=0
while i<len(quiet):
    if quiet[i]:
        j=i
        while j<len(quiet) and quiet[j]: j+=1
        keep=min(j-i,int(MAXG/0.02)); h=keep//2
        out.extend(a[i*win:(i+h)*win]); out.extend(a[(j-(keep-h))*win:j*win]); cut+=(j-i-keep)*0.02; i=j
    else:
        out.extend(a[i*win:(i+1)*win]); i+=1
o=wave.open(dst,'w'); o.setnchannels(1); o.setsampwidth(2); o.setframerate(sr); o.writeframes(out.tobytes()); o.close()
print(f"{src} cut {cut:.2f}s")
