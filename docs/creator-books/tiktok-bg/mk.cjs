const {chromium}=require('playwright');const fs=require('fs');const S='/tmp/claude-0/-home-user-georgialea-site/449620df-09ad-5551-9222-45e9645e29f9/scratchpad/';
const u=p=>'file://'+S+p;
const sets={dog:{bg:'#1b1530',a:'#f2a93b',wall:fs.readFileSync('dog.css','utf8'),L:['dl/raw/601.png','dl/raw/604.png'],R:['daily/d01/raw/601.png','dl/raw/605.png'],far:['dl/raw/602.png','dl/raw/603.png']},
 cat:{bg:'#1c1030',a:'#ff7eb6',wall:fs.readFileSync('cat.css','utf8'),L:['cat/raw/601.png','cat/raw/701.png'],R:['daily/d01/raw/602.png','cat/raw/702.png'],far:['cat/raw/602.png','cat/raw/130.png']}};
(async()=>{const b=await chromium.launch();for(const k in sets){const c=sets[k];
const card=(src,x,y,w,h,r)=>`<div style="position:absolute;left:${x}px;top:${y}px;width:${w}px;height:${h}px;transform:rotate(${r}deg);border:10px solid #fff;border-radius:22px;background:url('${u(src)}') center/cover;box-shadow:0 24px 50px #0009"></div>`;
const html=`<html><body style="margin:0;width:1920px;height:1080px;overflow:hidden;background:${c.wall} 0 0/240px 240px,radial-gradient(60% 70% at 50% 45%,${c.a}55,${c.bg} 70%) ${c.bg}">
${card(c.far[0],-60,560,330,440,-8)}${card(c.L[0],120,120,380,500,-6)}${card(c.L[1],430,470,400,400,5)}
${card(c.R[1],1090,470,400,400,-5)}${card(c.R[0],1420,120,380,500,6)}${card(c.far[1],1650,560,330,440,8)}
</body></html>`;
const p=await b.newPage({viewport:{width:1920,height:1080}});fs.writeFileSync(`${k}.html`,html);await p.goto(u(`ttbg/${k}.html`));await p.waitForTimeout(800);await p.screenshot({path:`tiktok-bg-${k}.jpg`,type:'jpeg',quality:90});await p.close();}
await b.close();})();
