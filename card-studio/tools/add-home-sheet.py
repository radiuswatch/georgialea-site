#!/usr/bin/env python3
"""Add the standard "Save to your Home Screen" pop-up to a digital card page.

STANDARD FEATURE (Joseph, 2026-12-15: "Every card gets this also"): every card shows this
pop-up 2.5 s after opening, once per visitor, only in a normal browser tab (never when opened
from the Home Screen). "Add to Home Screen" opens Android/Chrome's own install prompt; on
iPhone/iPad it shows the 3 steps pointing at Safari's Share button; elsewhere the written steps.

Usage:
  python3 -I tools/add-home-sheet.py <card folder> --title "Save Pastor Smith's card" \
      --accent "#d6b25e" --accent-hi "#f1d68c" --accent-ink "#22160a" \
      --panel "#1f1d1a" --panel-2 "#0f0e0c" --text "#f7f1e3" --muted "#b8ae98" --line "rgba(214,178,94,.30)"

Needs in the folder: index.html with one </style> and one </body>, apple-touch-icon.png,
manifest.webmanifest. Copies sw.js next to it (installable on Android). Safe to run once
(refuses if the page already has id="sheet").
"""
import argparse, os, sys

SW = """// Lets phones install this card to the Home Screen. Pages always load fresh from the network.
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', e => e.waitUntil(self.clients.claim()));
self.addEventListener('fetch', () => {});
"""

CSS = """  /* Home Screen pop-up (standard on every card; tools/add-home-sheet.py) */
  .hs-sheet { position:fixed; left:50%; bottom:calc(14px + env(safe-area-inset-bottom,0px)); transform:translate(-50%,140%); width:min(440px,calc(100% - 24px)); z-index:60;
              background:linear-gradient(180deg,{panel},{panel2}); color:{text}; border:1px solid {line}; border-radius:22px; padding:16px 16px 14px; box-shadow:0 20px 50px -10px #000; transition:transform .4s ease; text-align:left; }
  .hs-sheet.show { transform:translate(-50%,0); }
  .hs-head { display:grid; grid-template-columns:48px 1fr auto; gap:12px; align-items:center; }
  .hs-icon { width:48px; height:48px; border-radius:12px; overflow:hidden; border:1px solid {accent}; }
  .hs-icon img { width:100%; height:100%; object-fit:cover; display:block; }
  .hs-kicker { font-size:11px; letter-spacing:.2em; color:{accent}; margin:0; font-weight:700; }
  .hs-title { margin:2px 0 0; font-weight:700; font-size:16px; color:{text}; }
  .hs-x { background:none; border:0; color:{muted}; font-size:26px; line-height:1; cursor:pointer; padding:4px 6px; }
  .hs-steps { margin:12px 0 0; padding:12px 14px; background:rgba(127,127,127,.12); border-radius:14px; font-size:14px; display:none; }
  .hs-steps.open { display:block; } .hs-steps ol { margin:0; padding-left:20px; } .hs-steps li { margin:4px 0; }
  .hs-btns { display:grid; grid-template-columns:1fr 1fr; gap:10px; margin-top:12px; }
  .hs-btns button { border-radius:12px; padding:11px; font:700 14.5px system-ui,-apple-system,sans-serif; cursor:pointer; }
  .hs-btns .hs-yes { background:linear-gradient(160deg,{accent_hi},{accent}); color:{accent_ink}; border:0; }
  .hs-btns .hs-no { background:transparent; color:{muted}; border:1px solid {line}; }
  .hs-ios { position:fixed; left:50%; bottom:calc(64px + env(safe-area-inset-bottom,0px)); transform:translateX(-50%); width:min(420px,calc(100% - 28px)); z-index:70; display:none;
            background:#fff; color:#141416; border-radius:18px; padding:16px 16px 14px; text-align:center; font-size:15.5px; line-height:1.45; }
  .hs-ios.show { display:block; box-shadow:0 0 0 100vmax rgba(7,7,7,.74), 0 18px 50px -10px rgba(0,0,0,.7); }
  .hs-ios p { margin:4px 0 0; } .hs-ios p:first-child { margin-top:0; } .hs-small { margin-top:6px !important; font-size:13px; color:#55585e; }
  .hs-share { display:inline-grid; place-items:center; width:26px; height:26px; border-radius:7px; background:#e9f1ff; color:#0a64e8; vertical-align:-6px; }
  .hs-share svg { width:17px; height:17px; }
  .hs-ios button { margin-top:12px; border:0; border-radius:12px; padding:10px 22px; font:700 14.5px system-ui,-apple-system,sans-serif; color:{accent_ink}; background:linear-gradient(160deg,{accent_hi},{accent}); cursor:pointer; }
  .hs-arrow { position:absolute; left:50%; bottom:-50px; transform:translateX(-50%); font-size:38px; color:#fff; text-shadow:0 2px 10px rgba(0,0,0,.6); animation:hsbob 1s ease-in-out infinite; }
  .hs-ios.ipad { bottom:auto; top:calc(70px + env(safe-area-inset-top,0px)); left:auto; right:14px; transform:none; }
  .hs-ios.ipad .hs-arrow { bottom:auto; top:-46px; left:auto; right:30px; transform:rotate(180deg); }
  @keyframes hsbob { 50% { margin-bottom:-8px; } }
  @media (prefers-reduced-motion: reduce) { .hs-arrow { animation:none; } .hs-sheet { transition:none; } }
"""

HTML = """<div class="hs-sheet" id="sheet" role="dialog" aria-label="Save this card to your Home Screen">
  <div class="hs-head">
    <div class="hs-icon"><img src="apple-touch-icon.png" alt=""></div>
    <div><p class="hs-kicker">HOME SCREEN</p><p class="hs-title">{title}</p></div>
    <button class="hs-x" type="button" id="hsX" aria-label="Close">&times;</button>
  </div>
  <div class="hs-steps" id="hsSteps"><ol>
    <li><b>iPhone:</b> tap the <b>Share</b> button in Safari, swipe up on the menu, then tap <b>Add to Home Screen</b>.</li>
    <li><b>Android:</b> tap the <b>&#8942;</b> menu in Chrome, then <b>Add to Home screen</b>.</li>
  </ol></div>
  <div class="hs-btns"><button class="hs-yes" type="button" id="hsYes">Show me how</button><button class="hs-no" type="button" id="hsNo">Not now</button></div>
</div>
<div class="hs-ios" id="hsIos" role="dialog" aria-label="Add to Home Screen on iPhone">
  <p><b>1.</b> Tap the <b>Share</b> button <span class="hs-share" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3v12M7 8l5-5 5 5"/><path d="M5 12v7a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2v-7"/></svg></span> in Safari's bar.</p>
  <p><b>2.</b> <b>Swipe up</b> on the Share menu (past Copy and Reading List).</p>
  <p><b>3.</b> Tap <b>Add to Home Screen</b>, then <b>Add</b>.</p>
  <p class="hs-small">No Share button? Tap <b>&ctdot;</b> first. Inside Instagram or Facebook, open this card in Safari.</p>
  <button type="button" id="hsOk">Got It</button>
  <span class="hs-arrow" aria-hidden="true">&darr;</span>
</div>
<script>
(function(){
  var sheet=document.getElementById('sheet'),KEY='hs-'+location.hostname,seen=false;try{seen=localStorage.getItem(KEY)==='1'}catch(e){}
  var standalone=window.matchMedia('(display-mode: standalone)').matches||navigator.standalone;
  function closeSheet(){sheet.classList.remove('show');try{localStorage.setItem(KEY,'1')}catch(e){}}
  if(!seen&&!standalone)setTimeout(function(){sheet.classList.add('show')},2500);
  document.getElementById('hsX').addEventListener('click',closeSheet);
  document.getElementById('hsNo').addEventListener('click',closeSheet);
  var yes=document.getElementById('hsYes'),hint=document.getElementById('hsIos');
  var isIOS=/iPad|iPhone|iPod/.test(navigator.userAgent)||(navigator.platform==='MacIntel'&&navigator.maxTouchPoints>1);
  var isIPad=/iPad/.test(navigator.userAgent)||(navigator.platform==='MacIntel'&&navigator.maxTouchPoints>1);
  var installEvt=null;
  if('serviceWorker' in navigator)navigator.serviceWorker.register('sw.js').catch(function(){});
  window.addEventListener('beforeinstallprompt',function(e){e.preventDefault();installEvt=e;yes.textContent='Add to Home Screen'});
  window.addEventListener('appinstalled',closeSheet);
  if(isIOS)yes.textContent='Add to Home Screen';
  yes.addEventListener('click',async function(){
    if(installEvt){installEvt.prompt();try{await installEvt.userChoice}catch(e){}installEvt=null;closeSheet();return}
    if(isIOS){closeSheet();hint.classList.toggle('ipad',isIPad);hint.classList.add('show');return}
    if(yes.dataset.open){closeSheet();return}
    document.getElementById('hsSteps').classList.add('open');yes.textContent='Got It';yes.dataset.open='1';
  });
  document.getElementById('hsOk').addEventListener('click',function(){hint.classList.remove('show')});
})();
</script>
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("folder")
    ap.add_argument("--title", required=True, help='e.g. "Save Pastor Smith\'s card"')
    for k, d in [("accent", "#d6b25e"), ("accent-hi", "#f1d68c"), ("accent-ink", "#22160a"), ("panel", "#1f1d1a"),
                 ("panel-2", "#0f0e0c"), ("text", "#f7f1e3"), ("muted", "#b8ae98"), ("line", "rgba(214,178,94,.30)")]:
        ap.add_argument("--" + k, default=d)
    a = ap.parse_args()
    page = os.path.join(a.folder, "index.html")
    s = open(page, encoding="utf-8").read()
    if 'id="sheet"' in s:
        sys.exit("already has a Home Screen pop-up (id=\"sheet\"): " + page)
    for need in ("apple-touch-icon.png", "manifest.webmanifest"):
        if not os.path.exists(os.path.join(a.folder, need)):
            sys.exit("missing " + need + " in " + a.folder)
    if s.count("</style>") < 1 or s.count("</body>") != 1:
        sys.exit("page needs a </style> and exactly one </body>")
    css = CSS
    for k, v in {"{panel}": a.panel, "{panel2}": a.panel_2, "{text}": a.text, "{line}": a.line, "{accent}": a.accent,
                 "{accent_hi}": a.accent_hi, "{accent_ink}": a.accent_ink, "{muted}": a.muted}.items():
        css = css.replace(k, v)
    title = a.title.replace("&", "&amp;").replace("<", "&lt;")
    i = s.rindex("</style>")
    s = s[:i] + css + s[i:]
    s = s.replace("</body>", HTML.replace("{title}", title) + "</body>")
    open(page, "w", encoding="utf-8").write(s)
    sw = os.path.join(a.folder, "sw.js")
    if not os.path.exists(sw):
        open(sw, "w").write(SW)
    print("Home Screen pop-up added:", page)


if __name__ == "__main__":
    main()
