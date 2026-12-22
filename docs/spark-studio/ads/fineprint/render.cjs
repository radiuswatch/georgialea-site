const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
const font="@import url('https://fonts.googleapis.com/css2?family=Montserrat:wght@600;800&display=swap');";
const base=`<style>${font}html,body{margin:0;width:1080px;height:1920px;background:transparent;font-family:Montserrat,sans-serif;overflow:hidden}
.cap{position:absolute;left:60px;right:60px;bottom:330px;text-align:center}.cap span{display:inline;background:rgba(5,7,15,.82);color:#fff;font-weight:800;font-size:68px;line-height:1.38;padding:8px 22px;border-radius:18px;-webkit-box-decoration-break:clone;box-decoration-break:clone}
.cap b{color:#F87171}.cap i{font-style:normal;color:#6EE7B7}
.top{bottom:auto;top:240px}.pill{position:absolute;left:50%;top:230px;transform:translateX(-50%);font-weight:800;font-size:76px;color:#6EE7B7;background:rgba(5,7,15,.85);border:6px solid rgba(110,231,183,.8);border-radius:999px;padding:22px 54px;white-space:nowrap;box-shadow:0 0 70px -10px rgba(110,231,183,.9)}</style>`;
const caps={c1:'<div class="cap"><span>I bought the <b>UNLIMITED</b> plan.</span></div>',
 c2:'<div class="cap"><span>"Unlimited... after the daily limit... in the slow line... on weekends."</span></div>',
 c3:'<div class="cap"><span>So... not unlimited.</span></div>',
 c4:'<div class="pill">Video · 70¢</div><div class="cap"><span>See the price first.<br><i>Pay only for what you make.</i></span></div>'};
for(const [k,v] of Object.entries(caps)){await p.setContent(base+v);await p.waitForTimeout(400);await p.screenshot({path:k+'.png',omitBackground:true});}
await p.goto('file://'+process.cwd()+'/end.html');await p.waitForTimeout(800);await p.screenshot({path:'end.png'});await b.close()})();
