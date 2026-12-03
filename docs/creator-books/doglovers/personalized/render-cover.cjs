// node render-cover.cjs cover.html out.jpg [out.pdf] : renders a personalized cover at 200 dpi (1700x2200) and, if asked, a letter PDF page.
const {chromium}=require('playwright');const [,,inp,jpg,pdf]=process.argv;
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:816,height:1056},deviceScaleFactor:1700/816});
await p.goto('file://'+require('path').resolve(inp));await p.waitForTimeout(1200);await p.screenshot({path:jpg,type:'jpeg',quality:90});
if(pdf)await p.pdf({path:pdf,width:'8.5in',height:'11in',printBackground:true,pageRanges:'1'});await b.close();})();
