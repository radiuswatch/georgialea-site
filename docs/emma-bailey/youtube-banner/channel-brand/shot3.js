const {chromium}=require('playwright');const D=process.argv[2];
(async()=>{const b=await chromium.launch();
for (const [n,w,h] of [['banner-christmas',2560,1440],['banner-newyear',2560,1440],['banner-countdown',2560,1440],['welcome',1080,1080],['ep1thumb',1280,720]]){
 const p=await b.newPage({viewport:{width:w,height:h}});await p.goto('file://'+D+'/'+n+'.html');await p.waitForTimeout(2500);
 await p.screenshot({path:D+'/'+n+'.png'});await p.close();}
await b.close()})()
