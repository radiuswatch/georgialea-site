#!/usr/bin/env python3
"""Add the standard day/night (sun/moon) switch to a digital card page.

STANDARD FEATURE: every card gets this switch (top-left of the hero top bar).

Usage:
  python3 -I tools/add-day-night.py <card index.html> <preset>
  python3 -I tools/add-day-night.py <card index.html> custom <light-palette.css>

Presets: app (App Planet green), galea (GALEA green+gold), sunshine (black+gold).
For a new client, write a small CSS file of `html[data-mode="light"] ...` rules
(redefine the card's color variables + any literal dark backgrounds) and use
`custom`. Requirements on the page: one `<div class="topbar">`, one `</style>`,
one `</head>`, one `</body>`. Safe to run once (refuses if already added).

Behaviour: default = dark. Tapping the pill slides the gold knob right, shows a
sun, sets html[data-mode="light"]; choice saved in localStorage "card-mode"
(wrapped in try/catch) and re-applied before paint by an inline <head> script.
"""
import sys

MOON = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg>'

COMMON_CSS = '''
  /* Day / night switch (standard feature) */
  .topbar { justify-content: space-between !important; align-items: center; }
  .mode { width: 86px; height: 46px; border-radius: 999px; padding: 4px; border: 1px solid var(--line); background: rgba(0,0,0,.38); backdrop-filter: blur(6px); cursor: pointer; display: flex; align-items: center; }
  .knob { width: 36px; height: 36px; border-radius: 50%; display: grid; place-items: center; background: linear-gradient(160deg, #f6e08f, #c9a24a); color: #2a1d05; box-shadow: 0 4px 12px rgba(0,0,0,.35); transition: transform .28s ease; }
  .knob svg { width: 19px; height: 19px; }
  html[data-mode="light"] .knob { transform: translateX(40px); }
  html[data-mode="light"] .mode { background: rgba(255,255,255,.75); }
  html[data-mode="light"] { color-scheme: light; }
  @media (prefers-reduced-motion: reduce) { .knob { transition: none; } }
'''

PRESETS = {
  'app': '''
  html[data-mode="light"] { --space:#f2f6f1; --panel:#ffffff; --panel-2:#f8fbf7; --line:rgba(31,138,74,.28); --star:#0f1d13; --dust:#4b5a4f; --g:#1f9a52; --g-hi:#16743d; }
  html[data-mode="light"] .hero { background: radial-gradient(120% 70% at 80% 10%, #d3eedb 0%, #e8f4ea 45%, var(--space) 90%); }
  html[data-mode="light"] .hero-fade { background: linear-gradient(180deg, transparent 40%, rgba(242,246,241,.88) 80%, var(--space) 100%); }
  html[data-mode="light"] #stars { opacity: .35; filter: invert(1); }
  html[data-mode="light"] .round { background: rgba(255,255,255,.78); }
  html[data-mode="light"] h1 { color: var(--star); }
  html[data-mode="light"] .mb { background: rgba(255,255,255,.82); }
  html[data-mode="light"] .tile { background: linear-gradient(160deg, #8ff0b4, #34c46c 55%, #1f8a4a); color: #06230f; }
  html[data-mode="light"] .feature { background: radial-gradient(90% 120% at 100% 0%, #c9ecd5 0%, #e6f4ea 45%, #ffffff 100%); }
  html[data-mode="light"] .feature h3 { color: var(--star); }
  html[data-mode="light"] .feature .cta { background: #34c46c; }
''',
  'galea': '''
  html[data-mode="light"] { --deep:#f5f1e4; --paper:#13301d; --muted:#4d5f52; --line:rgba(154,116,24,.38); --gold-hi:#8a6510; }
  html[data-mode="light"] .hero { background: radial-gradient(120% 70% at 50% 0%, #e7efe2 0%, #f3efe0 60%, var(--deep) 100%); }
  html[data-mode="light"] .hero-fade { background: linear-gradient(180deg, transparent 45%, rgba(245,241,228,.88) 82%, var(--deep) 100%); }
  html[data-mode="light"] #dust { opacity: .5; filter: brightness(.6); }
  html[data-mode="light"] .round { background: rgba(255,255,255,.78); }
  html[data-mode="light"] h1 { color: var(--paper); }
  html[data-mode="light"] .mb { background: rgba(255,255,255,.82); }
  html[data-mode="light"] .tile { background: linear-gradient(160deg, #F2CF6A, #D8A82B 55%, #a87f17); color: #1b1404; }
  html[data-mode="light"] .feature .kick, html[data-mode="light"] .feature h3 em { color: #F2CF6A; }
  html[data-mode="light"] .link { background: linear-gradient(180deg, #ffffff, #f8f5ea); }
  html[data-mode="light"] .slogan { color: #8a6510; }
''',
  'sunshine': '''
  html[data-mode="light"] { --black:#f7f1e3; --panel:#ffffff; --panel-2:#fbf6ea; --cream:#2a1d08; --muted:#6b5a3a; --line:rgba(156,107,28,.35); }
  html[data-mode="light"] .hero::after { background: linear-gradient(180deg, rgba(247,241,227,0) 0%, rgba(247,241,227,.08) 35%, rgba(247,241,227,.72) 58%, rgba(247,241,227,.96) 74%, var(--black) 100%); }
  html[data-mode="light"] h1 { background: linear-gradient(180deg, #c99a35 0%, #9c6b1c 55%, #6e4a10 100%); -webkit-background-clip: text; background-clip: text; color: transparent; }
  html[data-mode="light"] .chips li { color: #7a5410; background: rgba(255,255,255,.7); }
  html[data-mode="light"] .round { background: rgba(255,255,255,.8); color: #7a5410; }
  html[data-mode="light"] .actions .ghost { background: rgba(255,255,255,.85); color: #7a5410; }
  html[data-mode="light"] .slogan { color: #8a6510; }
  html[data-mode="light"] .sheet { background: linear-gradient(180deg, #ffffff, #fbf6ea); }
  html[data-mode="light"] .steps { background: rgba(156,107,28,.08); }
''',
}

JS = '''
<script>
  (function () {
    const root = document.documentElement, btn = document.getElementById('modeBtn'), knob = document.getElementById('knob');
    const MOON = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg>';
    const SUN = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="4.5" fill="currentColor"/><path d="M12 1.5v2.5M12 20v2.5M1.5 12H4M20 12h2.5M4.6 4.6l1.8 1.8M17.6 17.6l1.8 1.8M4.6 19.4l1.8-1.8M17.6 6.4l1.8-1.8"/></svg>';
    function paint() { const light = root.getAttribute('data-mode') === 'light'; knob.innerHTML = light ? SUN : MOON; btn.setAttribute('aria-label', light ? 'Switch to dark mode' : 'Switch to light mode'); }
    btn.addEventListener('click', () => { const light = root.getAttribute('data-mode') !== 'light'; if (light) root.setAttribute('data-mode', 'light'); else root.removeAttribute('data-mode'); try { localStorage.setItem('card-mode', light ? 'light' : 'dark'); } catch (e) {} paint(); });
    paint();
  })();
</script>
</body>'''

EARLY = '<script>try{if(localStorage.getItem("card-mode")==="light")document.documentElement.setAttribute("data-mode","light")}catch(e){}</script>\n'


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    path, preset = sys.argv[1], sys.argv[2]
    light = open(sys.argv[3]).read() if preset == 'custom' else PRESETS[preset]
    s = open(path).read()
    if 'id="modeBtn"' in s:
        sys.exit('switch already present: ' + path)
    for tag in ('<div class="topbar">', '</style>', '</head>', '</body>'):
        if s.count(tag) != 1:
            sys.exit(f'expected exactly one {tag!r} in {path}')
    s = s.replace('</style>', COMMON_CSS + light + '</style>', 1)
    s = s.replace('</head>', EARLY + '</head>', 1)
    s = s.replace('<div class="topbar">', '<div class="topbar">\n      <button class="mode" type="button" id="modeBtn" aria-label="Switch to light mode"><span class="knob" id="knob">' + MOON + '</span></button>', 1)
    s = s.replace('</body>', JS, 1)
    open(path, 'w').write(s)
    print('day/night switch added:', path)


if __name__ == '__main__':
    main()
