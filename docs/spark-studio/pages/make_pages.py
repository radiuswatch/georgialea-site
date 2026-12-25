import os
OUT=__import__('sys').argv[1] if len(__import__('sys').argv)>1 else '.'
UPD='December 22, 2026'
HEAD='''<!doctype html><html lang="en"><head><meta charset="utf-8"><script>try{document.documentElement.setAttribute("data-theme",localStorage.getItem("spark-theme")||"dark")}catch(e){document.documentElement.setAttribute("data-theme","dark")}</script>
<script>try{document.cookie="humans_21909=1; path=/; max-age=31536000; SameSite=Lax"}catch(e){}</script>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>%s</title><meta name="description" content="%s">
<link rel="icon" href="img/favicon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="img/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&family=Space+Grotesk:wght@700&display=swap" rel="stylesheet">
<style>
:root{--bg:#F7F8FC;--card:#fff;--ink:#0F172A;--mut:#475569;--line:#E2E8F0;--acc:#2563EB;--acc2:#7C3AED;--ok:#047857;--err:#B91C1C}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#070A14;--card:#0F1424;--ink:#F1F5FF;--mut:#A3AECB;--line:#232B42;--acc:#60A5FA;--acc2:#A78BFA;--ok:#6EE7B7;--err:#FDA4AF}}
:root[data-theme="dark"]{--bg:#070A14;--card:#0F1424;--ink:#F1F5FF;--mut:#A3AECB;--line:#232B42;--acc:#60A5FA;--acc2:#A78BFA;--ok:#6EE7B7;--err:#FDA4AF}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.65 Inter,system-ui,sans-serif}
.in{max-width:820px;margin:0 auto;padding:0 16px}a{color:var(--acc)}
header{border-bottom:1px solid var(--line);background:var(--card)}header .in{display:flex;align-items:center;justify-content:space-between;padding-block:14px}
.logo{display:flex;align-items:center;gap:10px;font:700 19px 'Space Grotesk',Inter,sans-serif;color:var(--ink);text-decoration:none}
.back{font-weight:600;text-decoration:none}
h1,h2{font-family:'Space Grotesk',Inter,sans-serif;line-height:1.15;letter-spacing:-.02em}
h1{font-size:clamp(32px,6vw,46px);margin:40px 0 6px}h2{font-size:22px;margin:34px 0 8px}
.upd{color:var(--mut);margin:0 0 20px}p,li{color:var(--ink)}.mut{color:var(--mut)}
details{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:14px 18px;margin:10px 0}
summary{font-weight:700;cursor:pointer}details p{margin:10px 0 2px}
.box{background:var(--card);border:1px solid var(--line);border-radius:18px;padding:22px;margin:24px 0}
.cf{display:grid;gap:12px}.cf label{display:grid;gap:6px;font-weight:600;font-size:15px}
.cf input,.cf textarea,.cf select{width:100%%;border-radius:12px;border:1px solid var(--line);background:var(--bg);color:var(--ink);font:inherit;padding:12px 14px}
.cf textarea{min-height:130px;resize:vertical}
.btn{min-height:48px;border:0;border-radius:12px;background:linear-gradient(100deg,var(--acc),var(--acc2));color:#fff;font:700 16px Inter,sans-serif;padding:0 22px;cursor:pointer;justify-self:start}
.btn:disabled{opacity:.6}.hp{position:absolute;left:-9999px;width:1px;height:1px;overflow:hidden}
.msg{font-weight:600;margin:0}.msg:empty{display:none}.msg.err{color:var(--err)}.thanks{color:var(--ok);font-weight:700}
footer{border-top:1px solid var(--line);margin-top:50px;padding:24px 0 40px;color:var(--mut);font-size:15px}
footer .in{display:flex;flex-wrap:wrap;gap:8px 18px;justify-content:space-between}footer a{color:inherit}
</style></head><body>
<header><div class="in"><a class="logo" href="./"><svg width="30" height="30" viewBox="0 0 32 32" aria-hidden="true"><defs><linearGradient id="lg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#3B82F6"/><stop offset="1" stop-color="#A855F7"/></linearGradient></defs><rect width="32" height="32" rx="9" fill="url(#lg)"/><path d="M16 7l2.6 6.4L25 16l-6.4 2.6L16 25l-2.6-6.4L7 16l6.4-2.6z" fill="#fff"/></svg>Spark Studios</a><a class="back" href="./">← Back to the studio</a></div></header>
<main class="in">
'''
FOOT='''</main>
<footer><div class="in"><span>© 2026 Spark Studios</span><span><a href="help.html">Help</a> · <a href="help.html#contact">Contact us</a> · <a href="help.html#report">Report a creation</a> · <a href="terms.html">Terms</a> · <a href="terms.html#refunds">Refunds</a> · <a href="privacy.html">Privacy</a></span></div></footer>
%s</body></html>
'''
CONTACT='''<div class="box" id="contact"><h2 style="margin-top:0">Contact us</h2><p class="mut">Send us a message and we'll reply by email, usually within one business day.</p>
<form class="cf" id="cForm" novalidate>
<label class="hp" aria-hidden="true">Leave this empty <input type="text" name="hp" tabindex="-1" autocomplete="off"></label>
<label>Your name<input type="text" name="name" autocomplete="name" maxlength="100" required></label>
<label>Your email<input type="email" name="email" autocomplete="email" maxlength="200" required></label>
<label>Message<textarea name="msg" maxlength="4000" required placeholder="Tell us what you were creating and what happened."></textarea></label>
<p class="msg" id="cMsg" role="status" aria-live="polite"></p>
<button type="submit" class="btn" id="cSend">Send message</button>
</form></div>'''
REPORT='''<div class="box" id="report"><h2 style="margin-top:0">Report a creation</h2><p class="mut">Saw something created with Spark Studios that breaks our rules, or uses your photo without permission? Tell us and we'll look at it quickly. You don't need an account.</p>
<form class="cf" id="rForm" novalidate>
<label class="hp" aria-hidden="true">Leave this empty <input type="text" name="hp" tabindex="-1" autocomplete="off"></label>
<label>Link to the creation<input type="url" name="link" maxlength="300" required placeholder="https://sparkstudiosai.com/m/..."></label>
<label>What's wrong?<select name="why" required><option value="">Choose one</option><option value="sexual">Sexual or nude</option><option value="child">Involves a child</option><option value="person">Uses my photo or likeness without permission</option><option value="hate">Hate or harassment</option><option value="violence">Violence or gore</option><option value="copyright">Copies my work or brand</option><option value="other">Something else</option></select></label>
<label>Anything else? (optional)<textarea name="msg" maxlength="2000"></textarea></label>
<label>Your email, if you'd like a reply (optional)<input type="email" name="email" autocomplete="email" maxlength="200"></label>
<p class="msg" id="rMsg" role="status" aria-live="polite"></p>
<button type="submit" class="btn" id="rSend">Send report</button>
</form></div>'''
RJS='''<script>(function(){var f=document.getElementById('rForm');if(!f)return;var m=document.getElementById('rMsg'),s=document.getElementById('rSend');
function bad(t){m.className='msg err';m.textContent=t;}
f.addEventListener('submit',function(e){e.preventDefault();
if(!/([?&]id=|\\/m\\/)[A-Za-z0-9_-]{8,}/.test(f.link.value))return bad('Please paste the link to the creation.');
if(!f.why.value)return bad('Please choose what is wrong.');
s.disabled=true;s.textContent='Sending…';m.textContent='';
fetch('contact.php',{method:'POST',headers:{'Content-Type':'application/json'},credentials:'same-origin',body:JSON.stringify({kind:'report',link:f.link.value,why:f.why.value,msg:f.msg.value,email:f.email.value,hp:f.hp.value})})
.then(function(r){return r.json()}).then(function(r){if(r.ok){f.innerHTML='<p class="thanks">Thank you. We got your report and will look at it quickly.</p>';return;}bad(r.error||'Please try again.');s.disabled=false;s.textContent='Send report';})
.catch(function(){bad('Please check your connection and try again.');s.disabled=false;s.textContent='Send report';});});})();</script>'''
CJS='''<script>(function(){var f=document.getElementById('cForm'),m=document.getElementById('cMsg'),s=document.getElementById('cSend');
function bad(t){m.className='msg err';m.textContent=t;}
f.addEventListener('submit',function(e){e.preventDefault();
if(!f.name.value.trim())return bad('Please type your name.');
if(!/^[^\\s@]+@[^\\s@]+\\.[^\\s@]+$/.test(f.email.value.trim()))return bad('Please check your email address.');
if(f.msg.value.trim().length<5)return bad('Please type your message.');
s.disabled=true;s.textContent='Sending…';m.textContent='';
fetch('contact.php',{method:'POST',headers:{'Content-Type':'application/json'},credentials:'same-origin',body:JSON.stringify({name:f.name.value,email:f.email.value,msg:f.msg.value,hp:f.hp.value,page:'help'})})
.then(function(r){return r.json()}).then(function(r){if(r.ok){f.innerHTML='<p class="thanks">Thanks! Your message is on its way. We\\'ll reply by email.</p>';return;}bad(r.error||'Please try again.');s.disabled=false;s.textContent='Send message';})
.catch(function(){bad('Something went wrong. Please try again.');s.disabled=false;s.textContent='Send message';});});})();</script>'''

def qa(q,a): return f'<details><summary>{q}</summary><p>{a}</p></details>\n'
help_body='<h1>Help</h1><p class="upd">Quick answers for getting started. Can\'t find yours? <a href="#contact">Contact us</a>.</p>\n'
help_body+='<h2>Getting started</h2>\n'+''.join(qa(q,a) for q,a in [
 ("What can I create?","Pictures, videos from a photo, talking photos, voiceovers and songs, product photos, holiday cards, kids' books and coloring books. Open the studio and tap <b>Start here</b>: pick what you want to create and we set everything up for you."),
 ("Do I need any experience?","No. Say what you want in your own words, the way you'd describe it to a friend. Every goal on the Start here screen fills in an example you can change."),
 ("How do I write a good idea?","Say who or what is in it, where it is, and the feeling. For example: \"A golden retriever puppy in a red scarf playing in the snow, cozy and bright.\" Short and specific beats long and vague."),
 ("Can I try it free?","Yes. Visitors get one free picture, and new accounts start with free credits."),
 ("How do I sign in?","Type your email and we send you a 6-digit code. No password to remember. You stay signed in on that device for a year unless you sign out."),
])
help_body+='<h2>Prices and credits</h2>\n'+''.join(qa(q,a) for q,a in [
 ("How does pricing work?","1 credit = 1 cent. You buy credits when you need them, from $10. No subscription needed, and your credits never expire."),
 ("How do I know what something costs?","The price shows on the Create button before you create anything. Nothing is charged until you tap Create."),
 ("What if a creation fails?","Your credits come back automatically. You don't need to ask."),
 ("What if I don't like the result?","Try changing a few words, picking another style, or using Pro mode to choose a different model. Each new try is a new creation at its listed price. If something looks broken, <a href=\"#contact\">contact us</a> and we'll take a look."),
 ("Can I get a refund?","No. All credit purchases are final and credits can't be refunded or exchanged for cash. If a creation fails, though, its credits come back to your account automatically."),
])
help_body+='<h2>Your creations</h2>\n'+''.join(qa(q,a) for q,a in [
 ("Where do my creations go?","Under <b>Your creations</b> in the studio. Tap Download to save one to your phone or computer."),
 ("Can I use them for my business?","Yes. You can use what you create for personal and business use, including posts, ads and products, as long as you follow our <a href=\"terms.html\">Terms</a>."),
 ("Can I delete them?","Yes. Archive hides a creation; Delete removes its files for good."),
 ("Can I use Spark Studios in Claude or ChatGPT?","Yes. In the studio, open More tools and tap <b>Use in Claude or ChatGPT</b> for the steps."),
])
help_body+=CONTACT+'\n'+REPORT+'\n'

terms_body=f'''<h1>Terms of Use</h1><p class="upd">Last updated {UPD}</p>
<p>These terms cover your use of Spark Studios at sparkstudiosai.com (the "studio"). Spark Studios is operated by App Planet USA, a Georgia Lea company based in Austell, Georgia ("we", "us"). By using the studio you agree to these terms.</p>
<h2>1. Your account</h2><p>You sign in with your email address. Keep access to that email secure, because anyone who can read it can sign in. You must be at least 18, or use the studio with a parent or guardian's permission.</p>
<h2 id="refunds">2. Credits, payments and refunds</h2><p>Creations are paid for with credits: 1 credit equals 1 US cent. Prices are shown before you create anything. Credits are bought through our payment processor, Stripe, do not expire, and have no cash value. All purchases are final: credits are not refundable and cannot be exchanged for cash. If a creation fails, its credits are returned to your account automatically. Free credits and free tries have no cash value and may change or end at any time.</p>
<h3 id="pass">Studio Pass (monthly)</h3><p>The Studio Pass is optional. It is a monthly subscription: you pay the price shown (Starter $9.99, Creator $24.99 or Business $49.99 a month, plus any sales tax shown at checkout) and we add that pass's credits to your account each time a payment goes through. <b>It renews automatically every month until you cancel.</b> You can cancel any time from "Manage or cancel" in the studio; your pass then stops at the end of the month you already paid for, and no further payments are taken. Credits from a pass are the same as other credits: they never expire, even after you cancel. Payments are not refunded for a month that has started. The Business pass also takes 10% off the Business suite while it is active. We may change pass prices or credits for future months; we will email you at least 14 days before a change, and you can cancel before it applies.</p>
<h3 id="referrals">Share &amp; earn</h3><p>Every account has a share link. A new account created through it gets 100 extra credits. The person who shared gets 500 credits when that friend completes their first purchase of $10 or more. Rewards are credits only, have no cash value, and are limited to 20 a month per account. There is no reward for your own accounts, for the same card or network, or for anything we believe is faked to collect rewards, and a reward is taken back if the purchase it came from is refunded or disputed. We may change or end the program at any time; rewards already earned stay in your account.</p>
<h2>3. What you create</h2><p>As between you and us, you own what you create and may use it for personal and commercial purposes. AI-created work may not be protected by copyright in every country, and similar results can be created by other people. You are responsible for how you use your creations.</p>
<h2>4. What you upload</h2><p>Only upload photos, voices and other material you have the right to use. If you upload a photo or voice of another person, you must have their permission. You keep ownership of your uploads; you give us permission to process them only to create what you ask for.</p>
<h2>5. What's not allowed</h2><p>You may not use the studio to create or upload: sexual content involving anyone under 18, or any sexual content of a real person; content that harasses, threatens or impersonates a real person; fake images or voices of real people created to deceive; hate or violent extremist content; content that infringes someone else's rights, including trademarks and copyrighted characters; or anything illegal. We may refuse a request, remove content, and suspend accounts that break these rules, without a refund of credits used on that content.</p>
<h2>6. The service</h2><p>The studio uses third-party AI providers. <b>We do not use your uploads, prompts or creations to train AI models, we do not sell them, and we do not give anyone permission to train on them.</b> We send them to an AI provider only to create what you asked for. Results vary and may sometimes be inaccurate or unexpected. We work to keep the studio running but don't promise it will always be available, and we may change features and prices. The studio is provided "as is" to the fullest extent the law allows.</p>
<h2>7. Limits of liability</h2><p>To the fullest extent the law allows, we are not liable for indirect or consequential losses, and our total liability to you is limited to the amount you paid us in the 12 months before the claim.</p>
<h2>8. Changes and contact</h2><p>We may update these terms; the date above shows the latest version. These terms are governed by the laws of the State of Georgia, USA. Questions? <a href="help.html#contact">Contact us</a>.</p>
'''
priv_body=f'''<h1>Privacy Policy</h1><p class="upd">Last updated {UPD}</p>
<p>This policy explains what Spark Studios (operated by App Planet USA, a Georgia Lea company in Austell, Georgia) collects and how we use it. We keep it short and we don't sell your information.</p>
<h2>What we collect</h2><ul>
<li><b>Your email address</b>, to sign you in with a code and to send you messages about your account and purchases.</li>
<li><b>What you create and upload</b>: your ideas (prompts), photos, voice recordings and the results, so we can create them and show them in Your creations.</li>
<li><b>Credit history</b>: purchases, creations and refunds. Card details are handled by Stripe; we never see or store your card number.</li>
<li><b>Basic visit information</b>: pages viewed, where a visit came from, and an anonymous visitor check to stop abuse. We don't use advertising trackers.</li>
<li><b>Messages you send us</b> through the Contact us form.</li>
</ul>
<h2>How we use it</h2><p>To create what you ask for, run your account, prevent abuse, answer your messages and improve the studio. We only send emails about your account and what you create, and you can ask us to stop any other emails at any time.</p>
<h2>Who we share it with</h2><p>Only the services we need to run the studio: AI providers that process your request to create what you asked for, Stripe for payments, and our web host. They may use the data only to provide their service to us. <b>Your photos, voices, prompts and creations are never used by us to train AI models and are never sold.</b> We may share information if the law requires it.</p>
<h2>Using Spark Studios from Claude, ChatGPT or other AI apps</h2><p>If you connect Spark Studios to an AI app, you sign in with your email code and tap Allow. The app then gets a key that works only for your Spark Studios account. With it, the app can see your credit balance, our prices, your saved characters and your creations, and it can create new things with your credits, at most 2,000 credits a day. It can't see your payment details, change your account or delete anything.</p><p>We receive only what the app sends for each request: your description, any photo link, character names and settings. We don't see your conversation with the app. These requests are kept like any other creation. You can disconnect an app at any time under "Use in Claude or ChatGPT" in the studio; its key stops working at once.</p>
<h2>How long we keep it</h2><p>Your creations stay until you delete them; deleting removes the files. We keep credit records as long as needed for accounting and the law. You can ask us to delete your account and data at any time.</p>
<h2>Your choices</h2><p>You can download or delete your creations in the studio. You can delete your whole account yourself: in the studio, tap <b>Delete account</b> next to Sign out. This removes your email, creations and saved characters; we keep only the payment records the law requires. You can also ask us for a copy of your data or to correct it by <a href="help.html#contact">contacting us</a>.</p>
<h2>Children</h2><p>The studio isn't meant for children under 13 to use on their own, and we don't knowingly collect their information.</p>
<h2>Changes</h2><p>We may update this policy; the date above shows the latest version.</p>
'''
for name,title,desc,body,js in [
 # help.html is NOT made here any more: studio/help.html (the Help Center with guides and videos) is edited by hand.
 ('terms.html','Terms of Use · Spark Studios','The terms for using Spark Studios.',terms_body,''),
 ('privacy.html','Privacy Policy · Spark Studios','How Spark Studios handles your information.',priv_body,'')]:
    open(os.path.join(OUT,name),'w').write(HEAD%(title,desc)+body+FOOT%js)
print('ok')
