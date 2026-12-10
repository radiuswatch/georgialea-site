const {chromium}=require('playwright');const D=process.argv[2];
(async()=>{const b=await chromium.launch();
for (const [n,w,h,t] of [['banner',2560,1440,0],['watermark',150,150,1],['cover-episodes',1280,720,0],['cover-pageofday',1280,720,0],['cover-safety',1280,720,0]]){
 const p=await b.newPage({viewport:{width:w,height:h}});await p.goto('file://'+D+'/'+n+'.html');await p.waitForTimeout(2500);
 await p.screenshot({path:D+'/'+n+'.png',omitBackground:!!t});await p.close();}
await b.close()})()
