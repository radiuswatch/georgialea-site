"""Build claude.html, the "Use Spark Studios in Claude" page (Joseph, 2026-12-25: "Build everything and let's move in
that direction"). Reuses the header, footer and look of make_pages.py. Run: python3 make_claude_page.py OUTDIR"""
import os, sys, re
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'make_pages.py')).read()
ns = {}; exec(src[:src.index('def qa(')], ns)          # HEAD, FOOT and friends only (writes nothing)
HEAD, FOOT = ns['HEAD'], ns['FOOT']
OUT = sys.argv[1] if len(sys.argv) > 1 else '.'
ADDR = 'https://sparkstudiosai.com/mcp'
def code(t, label): return f'<div class="code"><code>{t}</code><button type="button" class="cp" data-c="{t}" aria-label="Copy {label}">Copy</button></div>'
def qa(q, a): return f'<details><summary>{q}</summary><p>{a}</p></details>\n'
STY = '''<style>
.hero{margin:34px 0 10px}.hero p{font-size:19px;color:var(--mut);margin:6px 0 18px}
.g{background:linear-gradient(100deg,var(--acc),var(--acc2));-webkit-background-clip:text;background-clip:text;color:transparent}
.cta{display:inline-flex;align-items:center;min-height:50px;border-radius:12px;background:linear-gradient(100deg,var(--acc),var(--acc2));color:#fff;font-weight:700;padding:0 24px;text-decoration:none}
.code{display:flex;gap:8px;align-items:center;background:var(--bg);border:1px solid var(--line);border-radius:12px;padding:10px 10px 10px 14px;margin:10px 0;overflow-x:auto}
.code code{flex:1;min-width:0;font:600 14px ui-monospace,Menlo,monospace;overflow-wrap:anywhere}
.cp{border:1px solid var(--line);background:var(--card);color:var(--ink);border-radius:9px;font:600 14px Inter,sans-serif;padding:8px 12px;cursor:pointer}
.jobs{display:grid;gap:10px;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));margin:12px 0}
.job{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:14px 16px}.job b{display:block}.job span{color:var(--mut);font-size:15px}
.chat{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:16px 18px;margin:16px 0}
.me,.cl{border-radius:14px;padding:10px 14px;margin:8px 0;max-width:92%}.me{background:linear-gradient(100deg,var(--acc),var(--acc2));color:#fff;margin-left:auto}
.cl{background:var(--bg);border:1px solid var(--line)}.tag{font-size:13px;font-weight:700;color:var(--mut);text-transform:uppercase;letter-spacing:.06em}
ol li{margin:6px 0}
</style>'''
JOBS = [('Product ad pictures', 'Your product in fresh scenes, in every social media size.'),
        ('A week of posts', 'Matching pictures with captions from one idea.'),
        ('Video ads', 'A short script, video shots and a voiceover.'),
        ('Old photo, new life', 'Sharpen, repair and color it, then watch it move.'),
        ('Talking avatars', 'A face photo says your words in a natural voice.'),
        ('Voiceovers and songs', 'Narration, jingles and sound effects for your videos.')]
PLUGIN_REPO = os.environ.get('SPARK_PLUGIN_REPO', 'radiuswatch/spark-studios-claude')   # owner/repo once the public GitHub repository exists
PLUGIN = (f'''<h2>Claude Code: the free Spark Studios plugin</h2>
<p>The plugin adds the connector plus ready-to-go jobs you start with one command. In Claude Code, type:</p>
{code('/plugin marketplace add ' + PLUGIN_REPO, 'first command')}
{code('/plugin install spark-studios@spark-studios', 'second command')}
<p>Then type <b>/mcp</b>, pick <b>spark-studios</b> and sign in. Try <b>/spark-studios:create-product-ad</b> to start.</p>
<div class="jobs">{''.join(f'<div class="job"><b>{a}</b><span>{b}</span></div>' for a, b in JOBS)}</div>

''' if PLUGIN_REPO else '<h2>Ready-to-go jobs</h2>\n<div class="jobs">' + ''.join(f'<div class="job"><b>{a}</b><span>{b}</span></div>' for a, b in JOBS) + '</div>\n')
body = STY + f'''
<section class="hero"><h1>Create with Spark Studios <span class="g">right inside Claude</span></h1>
<p>Ask for a picture, a video, a voiceover or a talking avatar in your chat. Claude shows you the price, you say yes, and Spark Studios creates it with your own credits.</p>
<a class="cta" href="./">Create your free account</a></section>

<div class="chat" aria-label="Example chat"><div class="tag">How it looks</div>
<div class="me">Create a square picture of my candle on a cozy winter windowsill for Instagram.</div>
<div class="cl">I can create that with Spark Studios. One picture with the top picture tool is <b>12 credits (12¢)</b>. Want me to go ahead?</div>
<div class="me">Yes</div>
<div class="cl">Done! Here is your picture, saved in your Spark Studios account. Want a tall version for Stories too?</div></div>

<h2>Set it up in the Claude app (web, desktop or phone)</h2>
<ol><li>Open <b>Settings → Connectors → Add custom connector</b>.</li>
<li>Name it <b>Spark Studios</b> and paste this address:</li></ol>
{code(ADDR, 'connector address')}
<ol start="3"><li>Tap <b>Connect</b>, sign in with your Spark Studios email and the code we send you, then tap <b>Allow</b>.</li>
<li>Start a chat and ask for anything you want to create.</li></ol>

{PLUGIN}<h2>Also works in ChatGPT and Kimi</h2>
<p><b>ChatGPT:</b> Settings → Apps &amp; Connectors → Advanced → turn on Developer mode, then Create, and paste the same address.<br>
<b>Kimi:</b> in Kimi Code, type <b>/mcp-config</b> and add the address with sign-in turned on.</p>

<h2>You stay in control</h2>
<ul><li>You always see the price first. Nothing is created until you say yes.</li>
<li>Pay as you go with Spark Studios credits (1 credit = 1¢). No subscription needed.</li>
<li>Each connected app has a daily spending limit, and anything that fails is refunded automatically.</li>
<li>Everything you create is saved in your Spark Studios account.</li>
<li>Disconnect an app any time from your account page.</li></ul>

<h2>Questions</h2>
{qa('Do I need a paid Claude plan?', 'Custom connectors are available on Claude plans that include connectors. Check Settings → Connectors in your Claude app. Spark Studios itself has no subscription: you only pay for what you create.')}
{qa('Can Claude spend my credits without asking?', 'No. Every creation needs your yes on the exact price, and each connected app also has a daily limit you can rely on.')}
{qa('Can I use my own photos?', 'Yes. Save your photos, products, logo or characters in the Brand Vault in Spark Studios, and Claude can use them in your creations.')}
{qa('Where do my creations go?', 'They are saved in your Spark Studios account, and Claude gives you a link to each one.')}
{qa('Something went wrong. Who do I contact?', 'Use the <a href="help.html#contact">contact form</a> and we will reply by email.')}
<p style="margin-top:30px"><a class="cta" href="./">Create your free account</a></p>
'''
JS = '''<script>document.querySelectorAll('.cp').forEach(function(b){b.addEventListener('click',function(){var t=b.getAttribute('data-c');
pt('pcopy');(navigator.clipboard?navigator.clipboard.writeText(t):Promise.reject()).then(function(){b.textContent='Copied';setTimeout(function(){b.textContent='Copy'},1500)}).catch(function(){});});});
function pt(e){try{if(localStorage.getItem('tr-off')==='1')return;var q=new URLSearchParams(location.search);var d=JSON.stringify({e:e,r:document.referrer,s:q.get('s')||q.get('utm_source')||''});if(navigator.sendBeacon&&navigator.sendBeacon('track.php',new Blob([d],{type:'application/json'})))return;fetch('track.php',{method:'POST',body:d,keepalive:true}).catch(function(){});}catch(x){}}
pt('pview');</script>'''
html = HEAD % ('Use Spark Studios in Claude · Create pictures and videos from your chat',
               'Connect Spark Studios to Claude, ChatGPT or Kimi and create pictures, videos, voiceovers and talking avatars right from your chat. You see the price first.') + body + FOOT % JS
assert not re.search(r'\b(make|makes|made|making)\b', re.sub(r'<[^>]+>', ' ', html.split('</style>')[-1]), re.I), 'make found'
assert '@' not in re.sub(r'<script.*?</script>', '', html.split('<main')[1], flags=re.S).replace('spark-studios@spark-studios', ''), 'email-like text'
open(os.path.join(OUT, 'claude.html'), 'w').write(html); print('wrote', os.path.join(OUT, 'claude.html'), len(html))
