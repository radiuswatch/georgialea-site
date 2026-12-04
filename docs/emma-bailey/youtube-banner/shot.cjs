const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:2560,height:1440}});
await p.goto('file://'+process.argv[2]+'/banner.html');await p.waitForTimeout(2500);
await p.screenshot({path:process.argv[2]+'/yt-banner-feb5.png'});
await p.evaluate(()=>{const d=document.createElement('div');d.style.cssText='position:absolute;left:507px;top:508px;width:1546px;height:423px;outline:6px dashed red;z-index:9';document.body.appendChild(d);const e=document.createElement('div');e.style.cssText='position:absolute;left:0;top:508px;width:2560px;height:423px;outline:4px dashed cyan;z-index:9';document.body.appendChild(e)});
await p.screenshot({path:process.argv[2]+'/check.png'});await b.close()})()
