import os, html
H = os.path.dirname(os.path.abspath(__file__)); e = html.escape
FONTS = 'https://fonts.googleapis.com/css2?family=Fredoka:wght@500;700&family=Nunito:wght@700;800;900&display=block'
def page(w, h, body, bg):
    return (f'<!doctype html><html><head><meta charset="utf-8"><link href="{FONTS}" rel="stylesheet"><style>*{{margin:0;box-sizing:border-box}}'
            f'body{{width:{w}px;height:{h}px;overflow:hidden;background:{bg};font-family:Nunito;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:60px;gap:36px}}'
            f'.t{{font:800 {64 if h>1500 else 54}px/1.15 Fredoka;color:#fff;text-shadow:0 4px 18px rgba(0,0,0,.35)}}.s{{font:800 38px/1.3 Nunito;color:#fff;opacity:.95}}'
            f'.card{{background:#fff;border-radius:28px;padding:26px;box-shadow:0 18px 50px rgba(0,0,0,.35)}}.ai{{position:absolute;bottom:34px;left:0;right:0;font:700 24px Nunito;color:#fff;opacity:.75}}'
            f'.pill{{display:inline-block;background:#fff;color:#1b1530;border-radius:99px;padding:18px 42px;font:900 40px Nunito}}</style></head><body>{body}'
            f'<div class="ai">AI-generated art · Dog Lovers</div></body></html>')
def img(p, mh): return f'<img src="file://{H}/{p}" style="max-height:{mh}px;max-width:100%;display:block;border-radius:14px">'
