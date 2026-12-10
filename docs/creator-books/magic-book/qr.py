# python3 qr.py -> out/qr-store.png, out/qr-youtube.png (used by print.py). Needs: pip install segno
import segno, pathlib
O = pathlib.Path(__file__).parent / 'out'
for name, url in (('store', 'https://appplanetusa.com/doglovers/store/'), ('youtube', 'https://www.youtube.com/@Coloryourdog')):
    segno.make(url, error='m').save(O / f'qr-{name}.png', scale=20, border=2)
    print(name, url)
