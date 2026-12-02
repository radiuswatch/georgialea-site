// node render.cjs <page.html> <firstId> <lastId>  -> design-NN.png at 3x, transparent
const { chromium } = require('playwright');
(async()=>{const [f,a,b]=process.argv.slice(2);const br=await chromium.launch();
const p=await br.newPage({viewport:{width:1600,height:2000},deviceScaleFactor:3});
await p.goto('file://'+process.cwd()+'/'+f);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(1000);
for(let i=+a;i<=+b;i++){await (await p.$('#d'+i)).screenshot({path:'design-'+String(i).padStart(2,'0')+'.png',omitBackground:true});}
await br.close();})();
