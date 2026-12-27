#!/usr/bin/env python3
"""Build the reading files for the Spark Studios AI books.

    python3 build.py [simply|beginners|pros ...] [--out DIR]

For each book this writes, under DIR/<slug>/:
    digital.pdf        customer download: cover, title, copyright, contents, chapters, back matter
    book.epub          EPUB 3 (cover image, nav + NCX table of contents)
    kdp/interior.pdf   KDP paperback interior: 6x9, no bleed, mirror margins, chapters on right-hand pages
    kdp/cover.pdf      KDP full wrap cover (back + spine + front, 0.125 in bleed)
    kdp/listing.txt    title, subtitle, author, description, keywords, categories

The book text is read from ../<slug>/*.md and is never changed (only typography: curly quotes and
invisible soft hyphens in the print files). See README.md.
"""
import argparse, hashlib, html, json, os, re, shutil, subprocess, sys, uuid, zipfile

import markdown
import pikepdf
import pyphen
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
BOOKS_DIR = os.path.dirname(HERE)
COVERS = os.path.join(BOOKS_DIR, 'covers')
FONTS = os.path.join(HERE, 'fonts')
AUTHOR = 'Joseph Townsel'
PUBLISHER = 'A Spark Studios Book'
SITE = 'sparkstudiosai.com'
PT = 72.0                     # points per inch
PAGE_W, PAGE_H = 6 * PT, 9 * PT

BOOKS = {
    'simply': dict(chapters=12, size='12pt', back=['closing', 'glossary', 'safety'],
                   ink='#1c4e5a', acc='#d66e46', back_bg='rgba(250,247,240,0.88)', back_ink='#1c4e5a'),
    'beginners': dict(chapters=15, size='11.5pt', back=['glossary', 'checklist'],
                      ink='#0e285a', acc='#ffb03b', back_bg='rgba(9,24,58,0.80)', back_ink='#ffffff'),
    'pros': dict(chapters=16, size='11.3pt', back=['appendix', 'glossary'],
                 ink='#080a28', acc='#f0c45c', back_bg='rgba(8,10,40,0.82)', back_ink='#ffffff'),
}
# Listing extras that are not in blurb.md
LISTING = {
    'simply': dict(categories=['COMPUTERS / Artificial Intelligence / General (COM004000)',
                               'COMPUTERS / Security / Online Safety & Privacy (choose the matching entry in the KDP category list)'],
                   keyword_fix={'beginners guide to ChatGPT and chatbots': 'beginners guide to chatbots'}),
    'beginners': dict(categories=['COMPUTERS / Artificial Intelligence / General (COM004000)',
                                  'BUSINESS & ECONOMICS / Small Business (BUS060000)'], keyword_fix={}),
    'pros': dict(categories=['COMPUTERS / Artificial Intelligence / General (COM004000)',
                             'BUSINESS & ECONOMICS / Entrepreneurship (BUS025000)'], keyword_fix={}),
}
SPREADS = ('safety', 'checklist')      # sections laid out to face each other in print
ROMAN = [(1000, 'm'), (900, 'cm'), (500, 'd'), (400, 'cd'), (100, 'c'), (90, 'xc'), (50, 'l'), (40, 'xl'),
         (10, 'x'), (9, 'ix'), (5, 'v'), (4, 'iv'), (1, 'i')]


def roman(n):
    s = ''
    for v, r in ROMAN:
        while n >= v:
            s += r
            n -= v
    return s


def esc(s):
    return html.escape(s, quote=False)


# ============================================================ Markdown -> HTML
def md_html(text):
    out = markdown.markdown(text, extensions=['tables', 'fenced_code', 'sane_lists', 'smarty'],
                            extension_configs={'smarty': {'smart_dashes': False, 'smart_angled_quotes': False}},
                            output_format='xhtml')
    # named entities from smarty -> characters (XHTML has no &rsquo; etc.)
    out = re.sub(r'&([A-Za-z]+);', lambda m: m.group(0) if m.group(1) in ('amp', 'lt', 'gt', 'quot') else html.unescape(m.group(0)), out)
    # task lists: "- [ ] item"
    out = re.sub(r'<li>(<p>)?\[[ xX]\]\s*', lambda m: '<li class="task">' + (m.group(1) or ''), out)
    # callout titles: a blockquote whose first paragraph is only bold text
    out = re.sub(r'<blockquote>.*?</blockquote>', lambda m: re.sub(r'<p><strong>([^<]*)</strong></p>', r'<p class="bt"><strong>\1</strong></p>', m.group(0)),
                 out, flags=re.S)
    return out


def smart_title(s):
    """Curly quotes for plain-text titles (same rules as the smarty extension, simplified)."""
    s = re.sub(r"(\w)'(\w)", '\u2019'.join([r'\1', r'\2']), s)
    s = re.sub(r"(^|[\s(\[])'", '\\1\u2018', s).replace("'", '\u2019')
    s = re.sub(r'(^|[\s(\[])"', '\\1\u201c', s).replace('"', '\u201d')
    return s


def split_title(md):
    """Return (title, rest) for a file that starts with '# Title'."""
    lines = md.strip('\n').split('\n')
    assert lines[0].startswith('# '), lines[0]
    return lines[0][2:].strip(), '\n'.join(lines[1:]).strip('\n') + '\n'


def read(slug, name):
    return open(os.path.join(BOOKS_DIR, slug, name + '.md'), encoding='utf-8').read()


def load_book(slug):
    cfg = BOOKS[slug]
    blocks = [b.strip() for b in re.split(r'^---\s*$', read(slug, '00-front'), flags=re.M)]
    meta = dict(slug=slug, copyright=[], front=[])
    # title block
    rest = []
    for ln in [l.strip() for l in blocks[0].split('\n') if l.strip()]:
        if ln.startswith('# '):
            meta['title'] = ln[2:]
        elif ln.startswith('## '):
            meta['subtitle'] = ln[3:]
        elif ln.startswith('*') and ln.endswith('*'):
            meta['tagline'] = ln.strip('*')
        elif ln.lower().startswith('by '):
            meta['byline'] = ln
        elif ln.startswith('Copyright'):
            meta['copyright'].append(ln)
        else:
            rest.append(ln)
    assert meta['byline'] == 'by ' + AUTHOR and PUBLISHER in rest, (meta, rest)
    for b in blocks[1:]:
        if b.startswith('## Contents'):
            continue
        if b.startswith('## '):                      # a prose section such as the preface
            t, body = split_title('#' + b[2:])
            body = re.sub(r'^###', '##', body, flags=re.M)
            meta['front'].append(dict(id='fm%d' % len(meta['front']), kind='fm', num=None, title=t, md=body))
        else:                                       # copyright paragraphs
            meta['copyright'] += [p.strip().strip('*').strip() for p in b.split('\n\n') if p.strip()]
    if len(meta['copyright']) == 1:                 # only the notice in the source: add the usual reservation line
        meta['copyright'].append('No part of this book may be reproduced in any form without written permission '
                                 'from the publisher, except for brief quotations in reviews.')
    secs = list(meta['front'])
    for i in range(1, cfg['chapters'] + 1):
        t, body = split_title(read(slug, 'ch%02d' % i))
        m = re.match(r'Chapter (\d+)[.:]\s+(.*)$', t)
        assert m and int(m.group(1)) == i, t
        secs.append(dict(id='ch%02d' % i, kind='ch', num=i, title=m.group(2), md=body))
    for name in cfg['back']:
        t, body = split_title(read(slug, name))
        secs.append(dict(id=name, kind='bm', num=None, title=t, md=body))
    for s in secs:
        s['html'] = md_html(s['md'])
        s['title_h'] = esc(smart_title(s['title']))
        s['cls'] = {'glossary': 'glossary', 'safety': 'checklist', 'checklist': 'checklist'}.get(s['id'], '')
        if s['id'] == 'glossary':                   # "**Term**\nDefinition" -> term on its own line
            s['html'] = re.sub(r'<p><strong>([^<]*)</strong>\n', r'<p><strong>\1</strong><br />', s['html'])
        rh = smart_title(s['title'])
        if len(rh) > 44 and ':' in rh:
            rh = rh.split(':')[0]
        s['rh'] = rh
    meta['sections'] = secs
    return meta


# ============================================================ print HTML
_hy = pyphen.Pyphen(lang='en_US', left=3, right=3)


def hyphenate(h):
    """Insert soft hyphens into long lowercase words of running text (not in headings, code or links)."""
    parts = re.split(r'(<[^>]+>)', h)
    skip = 0
    out = []
    for p in parts:
        if p.startswith('<'):
            m = re.match(r'<(/?)(\w+)', p)
            if m and m.group(2) in ('pre', 'code', 'h1', 'h2', 'h3', 'h4', 'a'):
                skip += -1 if m.group(1) else (0 if p.endswith('/>') else 1)
            out.append(p)
        elif skip or not p.strip():
            out.append(p)
        else:
            out.append(re.sub(r'(?<![\w./@&#-])([a-z]{7,})(?![\w./@-])',
                              lambda m: _hy.inserted(m.group(1), hyphen='\u00ad'), p))
    return ''.join(out)


def font_css():
    faces = [('Book Serif', '400-normal', 400, 'normal'), ('Book Serif', '400-italic', 400, 'italic'),
             ('Book Serif', '500-normal', 500, 'normal'), ('Book Serif', '600-normal', 600, 'normal'),
             ('Book Serif', '600-italic', 600, 'italic'), ('Book Serif', '700-normal', 700, 'normal')]
    css = ''
    for fam, f, w, st in faces:
        css += (f"@font-face{{font-family:'{fam}';src:url('file://{FONTS}/eb-garamond-latin-{f}.woff2') format('woff2');"
                f"font-weight:{w};font-style:{st};}}\n")
    # italic 700 is never used; map bold italic to 600 italic so Chromium does not synthesize (Type 3) glyphs
    css += (f"@font-face{{font-family:'Book Serif';src:url('file://{FONTS}/eb-garamond-latin-600-italic.woff2') format('woff2');"
            "font-weight:700;font-style:italic;}\n")
    for w in (600, 800):
        css += f"@font-face{{font-family:'Cover Sans';src:url('file://{FONTS}/montserrat-latin-{w}-normal.woff2') format('woff2');font-weight:{w};}}\n"
    css += "@font-face{font-family:'Book Mono';src:local('JetBrains Mono'),local('JetBrainsMono-Regular'),local('Liberation Mono');}\n"
    return css


def section_html(s, hy=True):
    lab = ''
    if s['kind'] == 'ch':
        lab = f'<div class="lab">Chapter</div><div class="num">{s["num"]}</div>'
    body = s['html']
    if body.lstrip().startswith('<p>') and s['id'] not in ('glossary',) + SPREADS:
        body = body.replace('<p>', '<p class="first">', 1)
    if hy:
        body = hyphenate(body)
    return (f'<section class="sec {s["cls"]}" id="{s["id"]}"><div class="opener">{lab}<h1>{s["title_h"]}</h1>'
            f'<div class="orn"></div></div>\n{body}</section>\n')


def title_html(meta):
    tag = f'<div class="tag">{esc(smart_title(meta["tagline"]))}</div>' if meta.get('tagline') else ''
    return (f'<section class="sec"><div class="titlepage"><div class="t">{esc(meta["title"])}</div><div class="rule"></div>'
            f'<div class="s">{esc(smart_title(meta["subtitle"]))}</div>{tag}'
            f'<div class="by">{AUTHOR}</div><div class="pub">{PUBLISHER}</div><div class="web">{SITE}</div></div></section>\n')


def copyright_html(meta):
    ps = ''.join(f'<p>{esc(smart_title(p))}</p>' for p in meta['copyright'])
    return (f'<section class="sec"><div class="copyright"><p><i>{esc(meta["title"])}</i><br />'
            f'{esc(smart_title(meta["subtitle"]))}</p>{ps}<p class="pub">{PUBLISHER}</p><p>{SITE}</p></div></section>\n')


def toc_html(meta, pages):
    items = ''
    prev = None
    for s in meta['sections']:
        cls = s['kind']
        gap = ' gap' if prev and prev != cls else ''
        n = str(s['num']) if s['kind'] == 'ch' else ''
        pg = pages.get(s['id'], '000')
        items += (f'<li class="{cls}{gap}"><a href="#{s["id"]}"><span class="n">{n}</span><span class="tt">{s["title_h"]}</span>'
                  f'<span class="pg">{pg}</span></a></li>\n')
        prev = cls
    return (f'<section class="sec toc" id="toc"><div class="opener"><h1>Contents</h1><div class="orn"></div></div>'
            f'<ol>{items}</ol></section>\n')


def page_doc(meta, pages, cover):
    css = font_css() + open(os.path.join(HERE, 'style.css')).read() + 'body{font-size:%s}' % BOOKS[meta['slug']]['size']
    body = ''
    if cover:
        body += f'<section class="cover"><img src="file://{COVERS}/cover-{meta["slug"]}.jpg" alt="Cover" /></section>\n'
    body += title_html(meta) + copyright_html(meta) + toc_html(meta, pages)
    for s in meta['sections']:
        body += section_html(s)
    return (f'<!doctype html><html lang="en"><head><meta charset="utf-8" /><title>{esc(meta["title"])}</title>'
            f'<meta name="author" content="{AUTHOR}" /><style>{css}</style></head><body>{body}</body></html>')


def render(html_text, pdf_path, outline=False):
    hp = pdf_path[:-4] + '.html'
    open(hp, 'w', encoding='utf-8').write(html_text)
    cmd = ['node', os.path.join(HERE, 'render.cjs'), hp, pdf_path] + (['--outline'] if outline else [])
    subprocess.run(cmd, check=True)


def section_starts(pdf_path):
    """Page index of every <h1> (Contents + each section), from the outline Chromium writes."""
    with pikepdf.open(pdf_path) as p:
        idx = {pg.objgen: i for i, pg in enumerate(p.pages)}
        with p.open_outline() as o:
            starts = [idx[it.destination[0].objgen] for it in o.root]
        return starts, len(p.pages)


def check_overflow(pdf_path, skip):
    """Words outside the 4.5 x 7.35 in text block (pdftotext bounding boxes)."""
    out = subprocess.run(['pdftotext', '-bbox', pdf_path, '-'], capture_output=True, text=True, check=True).stdout
    bad = []
    for i, pg in enumerate(out.split('<page ')[1:]):
        if i in skip:
            continue
        for m in re.finditer(r'xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">([^<]*)', pg):
            x0, y0, x1, y1 = map(float, m.groups()[:4])
            if x0 < 0.75 * PT - 2 or x1 > 5.25 * PT + 2 or y0 < 0.8 * PT - 3 or y1 > PAGE_H - 0.85 * PT + 3:
                bad.append((i, m.group(5), round(x0), round(y0), round(x1), round(y1)))
    return bad


# ============================================================ one edition (digital or kdp)
def build_edition(meta, work, kind):
    """kind = 'digital' (cover first, no blank pages) or 'kdp' (no cover, chapters on right-hand pages)."""
    cover = kind == 'digital'
    base = 1 if cover else 0                     # index of the title page in the Chromium render
    secs = meta['sections']
    ids = ['toc'] + [s['id'] for s in secs]
    pages = {}
    for attempt in range(4):
        raw = os.path.join(work, f'{kind}-raw.pdf')
        render(page_doc(meta, pages, cover), raw, outline=True)
        starts, n = section_starts(raw)
        assert len(starts) == len(ids), (len(starts), len(ids))
        assert starts[0] == base + 2, starts[:3]
        # final interior page list: ('src', i) or ('blank', None); roles for folios
        final = [('src', base, 'title', None), ('src', base + 1, 'copyright', None)]
        first_final = {}
        for k, sid in enumerate(ids):
            a = starts[k]
            b = starts[k + 1] if k + 1 < len(ids) else n
            # chapters start on a right-hand page (even index); the two-page checklists open as a spread (left page)
            if kind == 'kdp' and (len(final) % 2 == 1) != (sid in SPREADS):
                final.append(('blank', None, 'blank', None))
            first_final[sid] = len(final)
            for i in range(a, b):
                final.append(('src', i, 'opener' if i == a else 'body', sid))
        c = first_final['ch01']
        folio = [roman(j + 1) if j < c else str(j - c + 1) for j in range(len(final))]
        newpages = {s['id']: folio[first_final[s['id']]] for s in secs}
        if newpages == pages:
            break
        pages = newpages
    else:
        raise SystemExit('contents page numbers did not settle')
    skip = {0} if cover else set()
    over = check_overflow(raw, skip)
    if over:
        print('  WARNING text outside the text block:', over[:12])

    # ---- folio / running-head sheet, one page per final interior page
    rh = {s['id']: s['rh'] for s in secs}
    rh['toc'] = 'Contents'
    sheet = ''
    for j, (typ, src, role, sid) in enumerate(final):
        head = foot = ''
        if role in ('body',):
            head = esc(meta['title']) if j % 2 == 1 else esc(rh[sid])
        if role in ('body', 'opener'):
            foot = folio[j]
        sheet += f'<div class="fp"><div class="rh">{head}</div><div class="fo">{foot}</div></div>'
    fcss = font_css() + """
@page{size:6in 9in;margin:0}body{margin:0;font-family:'Book Serif'}
.fp{position:relative;width:6in;height:9in;break-after:page;overflow:hidden}
.rh{position:absolute;top:0.43in;left:0.75in;right:0.75in;text-align:center;font-size:9pt;font-variant-caps:all-small-caps;letter-spacing:0.13em;white-space:nowrap}
.fo{position:absolute;bottom:0.42in;left:0.75in;right:0.75in;text-align:center;font-size:9.6pt;letter-spacing:0.04em}"""
    sheet_pdf = os.path.join(work, f'{kind}-folios.pdf')
    render(f'<!doctype html><html><head><meta charset="utf-8" /><style>{fcss}</style></head><body>{sheet}</body></html>', sheet_pdf)

    pdf = pikepdf.open(raw)
    fol = pikepdf.open(sheet_pdf)
    assert len(fol.pages) == len(final), (len(fol.pages), len(final))
    src_pages = list(pdf.pages)
    # overlay folios onto the source pages first (while indices are the render's)
    for j, (typ, src, role, sid) in enumerate(final):
        if typ == 'src' and (fol.pages[j].obj.get('/Contents') is not None):
            src_pages[src].add_overlay(fol.pages[j])
    # insert blank pages (in order, so every earlier page is already in place)
    off = base
    order = []
    for j, (typ, src, role, sid) in enumerate(final):
        order.append(src if typ == 'src' else None)
    for j in range(len(order)):
        if order[j] is None:
            blank = pikepdf.Dictionary(Type=pikepdf.Name.Page, MediaBox=[0, 0, PAGE_W, PAGE_H],
                                       Resources=pikepdf.Dictionary(), Contents=pdf.make_stream(b''))
            pdf.pages.insert(j + off, pikepdf.Page(blank))
    assert len(pdf.pages) == len(final) + off
    n_int = len(final)

    if kind == 'kdp':
        # mirror margins: shift the text block toward the outside edge, gutter sized by page count
        min_in = 0.375 if n_int <= 150 else 0.5 if n_int <= 300 else 0.625 if n_int <= 500 else 0.75 if n_int <= 700 else 0.875
        inside = max(0.875, min_in + 0.375)
        shift = (inside - 0.75) * PT          # text block was centered with 0.75 in each side
        for j, pg in enumerate(pdf.pages):
            if '/Annots' in pg.obj:
                del pg.obj['/Annots']
            dx = shift if j % 2 == 0 else -shift   # even index = right-hand page, gutter on the left
            pg.contents_add(pdf.make_stream(b'q 1 0 0 1 %.3f 0 cm\n' % dx), prepend=True)
            pg.contents_add(pdf.make_stream(b'\nQ\n'))
        meta.setdefault('gutter', {})['kdp'] = (inside, 1.5 - inside)
    # bookmarks (digital) and page labels
    if '/Outlines' in pdf.Root:
        del pdf.Root['/Outlines']
    if kind == 'digital':
        with pdf.open_outline() as o:
            o.root.append(pikepdf.OutlineItem('Cover', 0))
            o.root.append(pikepdf.OutlineItem('Title Page', base))
            o.root.append(pikepdf.OutlineItem('Contents', base + first_final['toc']))
            for s in secs:
                t = smart_title(s['title'])
                if s['kind'] == 'ch':
                    t = f'Chapter {s["num"]}. {t}'
                o.root.append(pikepdf.OutlineItem(t, base + first_final[s['id']]))
        pdf.Root.PageMode = pikepdf.Name.UseOutlines
    nums = []
    if cover:
        nums += [0, pikepdf.Dictionary(P=pikepdf.String('Cover'))]
    nums += [base, pikepdf.Dictionary(S=pikepdf.Name.r, St=1), base + c, pikepdf.Dictionary(S=pikepdf.Name.D, St=1)]
    pdf.Root.PageLabels = pikepdf.Dictionary(Nums=pikepdf.Array(nums))
    title = meta['title'] + ': ' + meta['subtitle']
    with pdf.open_metadata(set_pikepdf_as_editor=False) as xmp:
        xmp['dc:title'] = title
        xmp['dc:creator'] = [AUTHOR]
        xmp['pdf:Producer'] = 'Spark Studios'
        xmp['xmp:CreatorTool'] = 'Spark Studios'
    pdf.docinfo['/Title'] = title
    pdf.docinfo['/Author'] = AUTHOR
    pdf.docinfo['/Subject'] = meta['subtitle']
    pdf.docinfo['/Creator'] = 'Spark Studios'
    pdf.docinfo['/Producer'] = 'Spark Studios'
    return pdf, dict(pages=len(pdf.pages), interior=n_int, final=final, first=first_final, folio=folio, pages_map=pages)


# ============================================================ EPUB 3
EPUB_CSS = """body{font-family:serif;line-height:1.45;margin:0 0.4em}
p{margin:0;text-indent:1.3em;text-align:justify}
h1+p,h2+p,h3+p,blockquote+p,ul+p,ol+p,pre+p,table+p,p.first,div.chap+p{text-indent:0}
h1{font-size:1.5em;text-align:center;margin:1.6em 0 1.2em;font-weight:normal;line-height:1.25;page-break-before:always}
div.chap{text-align:center;margin-top:2em;font-variant:small-caps;letter-spacing:0.15em;font-size:0.95em}
div.chap + h1{margin-top:0.3em}
h2{font-size:1.15em;margin:1.4em 0 0.5em;font-weight:bold;page-break-after:avoid}
h3{font-size:1.02em;font-style:italic;font-weight:normal;margin:1.1em 0 0.3em;page-break-after:avoid}
blockquote{margin:1em 0;padding:0.5em 0.8em;border-top:1px solid #444;border-bottom:1px solid #444}
blockquote p{text-indent:0;margin:0 0 0.4em}
p.bt{font-variant:small-caps;letter-spacing:0.08em}
ul,ol{margin:0.5em 0 0.6em 0;padding-left:1.4em}
li{margin-bottom:0.25em}
li.task{list-style-type:none}
li.task::before{content:"\\2610\\00a0"}
table{border-collapse:collapse;width:100%;margin:0.8em 0;font-size:0.9em}
th,td{border-bottom:1px solid #888;padding:0.25em 0.4em;text-align:left;vertical-align:top}
pre{white-space:pre-wrap;font-family:monospace;font-size:0.8em;margin:0.8em 0;padding:0.5em;border-left:3px solid #444}
.glossary p{text-indent:0;margin-bottom:0.6em;text-align:left}
.tp{text-align:center;margin-top:3em}
.tp .t{font-size:2em;margin-bottom:0.4em}
.tp .s{font-style:italic;font-size:1.15em;margin-bottom:1em}
.tp .by{margin-top:3em;font-variant:small-caps;letter-spacing:0.12em;font-size:1.2em}
.tp .pub{margin-top:2em;font-variant:small-caps;letter-spacing:0.12em}
.cp p{text-indent:0;margin-bottom:0.8em;font-size:0.85em;text-align:left}
nav ol{list-style-type:none;padding-left:0}
nav li{margin-bottom:0.45em}
.cover{text-align:center;margin:0;padding:0}
.cover img{max-width:100%;max-height:100%}"""


def xhtml(title, body, extra_head=''):
    return ('<?xml version="1.0" encoding="utf-8"?>\n<!DOCTYPE html>\n'
            '<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" lang="en" xml:lang="en">\n'
            f'<head><meta charset="utf-8" /><title>{esc(title)}</title><link rel="stylesheet" type="text/css" href="style.css" />'
            f'{extra_head}</head>\n<body>\n{body}\n</body>\n</html>\n')


def build_epub(meta, path):
    slug = meta['slug']
    bid = 'urn:uuid:' + str(uuid.uuid5(uuid.NAMESPACE_URL, f'https://{SITE}/books/{slug}'))
    title = meta['title']
    files = []                                      # (name, content, media, props, in_spine, toc_title)
    files.append(('cover.xhtml', xhtml('Cover', '<div class="cover"><img src="cover.jpg" alt="Cover of ' + esc(title) + '" /></div>'),
                  'application/xhtml+xml', '', True, None))
    tag = f'<p class="s" style="font-style:normal;font-size:0.95em">{esc(smart_title(meta["tagline"]))}</p>' if meta.get('tagline') else ''
    files.append(('title.xhtml', xhtml(title, f'<section epub:type="titlepage" class="tp"><p class="t">{esc(title)}</p>'
                                              f'<p class="s">{esc(smart_title(meta["subtitle"]))}</p>{tag}<p class="by">{AUTHOR}</p>'
                                              f'<p class="pub">{PUBLISHER}</p><p>{SITE}</p></section>'),
                  'application/xhtml+xml', '', True, 'Title Page'))
    cp = ''.join(f'<p>{esc(smart_title(p))}</p>' for p in meta['copyright'])
    files.append(('copyright.xhtml', xhtml('Copyright', f'<section epub:type="copyright-page" class="cp">{cp}<p>{PUBLISHER}</p><p>{SITE}</p></section>'),
                  'application/xhtml+xml', '', True, None))
    secs = meta['sections']
    navitems = ''
    for s in secs:
        lab = f'<div class="chap">Chapter {s["num"]}</div>' if s['kind'] == 'ch' else ''
        t = s['title_h']
        body = s['html']
        if body.lstrip().startswith('<p>'):
            body = body.replace('<p>', '<p class="first">', 1)
        et = {'ch': 'chapter', 'fm': 'preface', 'bm': {'glossary': 'glossary', 'appendix': 'appendix'}.get(s['id'], 'backmatter')}[s['kind']]
        cls = f' class="{s["cls"]}"' if s['cls'] else ''
        files.append((s['id'] + '.xhtml', xhtml(smart_title(s['title']), f'<section epub:type="{et}"{cls} id="{s["id"]}">{lab}<h1>{t}</h1>\n{body}</section>'),
                      'application/xhtml+xml', '', True, (f'Chapter {s["num"]}. ' if s['kind'] == 'ch' else '') + t))
    for name, content, media, props, sp, tt in files:
        if tt:
            navitems += f'<li><a href="{name}">{tt}</a></li>\n'
    nav = xhtml('Contents', f'<nav epub:type="toc" id="toc"><h1>Contents</h1><ol>\n{navitems}</ol></nav>\n'
                            '<nav epub:type="landmarks" hidden="hidden"><ol><li><a epub:type="cover" href="cover.xhtml">Cover</a></li>'
                            '<li><a epub:type="toc" href="nav.xhtml">Contents</a></li>'
                            f'<li><a epub:type="bodymatter" href="ch01.xhtml">Start Reading</a></li></ol></nav>')
    files.insert(3, ('nav.xhtml', nav, 'application/xhtml+xml', 'nav', True, None))
    # NCX for older readers
    pts = ''
    k = 0
    for name, content, media, props, sp, tt in files:
        if tt:
            k += 1
            pts += f'<navPoint id="np{k}" playOrder="{k}"><navLabel><text>{tt}</text></navLabel><content src="{name}" /></navPoint>\n'
    ncx = ('<?xml version="1.0" encoding="utf-8"?>\n<ncx xmlns="http://www.daisy.org/z3986/2005/ncx/" version="2005-1">'
           f'<head><meta name="dtb:uid" content="{bid}" /><meta name="dtb:depth" content="1" /><meta name="dtb:totalPageCount" content="0" />'
           f'<meta name="dtb:maxPageNumber" content="0" /></head><docTitle><text>{esc(title)}</text></docTitle><navMap>\n{pts}</navMap></ncx>\n')
    manifest = ('<item id="css" href="style.css" media-type="text/css" />\n'
                '<item id="cover-img" href="cover.jpg" media-type="image/jpeg" properties="cover-image" />\n'
                '<item id="ncx" href="toc.ncx" media-type="application/x-dtbncx+xml" />\n')
    spine = ''
    for name, content, media, props, sp, tt in files:
        iid = name.split('.')[0]
        pr = f' properties="{props}"' if props else ''
        manifest += f'<item id="{iid}" href="{name}" media-type="{media}"{pr} />\n'
        spine += f'<itemref idref="{iid}" />\n'
    opf = ('<?xml version="1.0" encoding="utf-8"?>\n'
           '<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="bookid" xml:lang="en">\n'
           '<metadata xmlns:dc="http://purl.org/dc/elements/1.1/">\n'
           f'<dc:identifier id="bookid">{bid}</dc:identifier>\n<dc:title id="t1">{esc(title)}</dc:title>\n'
           '<meta refines="#t1" property="title-type">main</meta>\n'
           f'<dc:title id="t2">{esc(smart_title(meta["subtitle"]))}</dc:title>\n<meta refines="#t2" property="title-type">subtitle</meta>\n'
           f'<dc:creator id="au">{AUTHOR}</dc:creator>\n<meta refines="#au" property="role" scheme="marc:relators">aut</meta>\n'
           '<dc:publisher>Spark Studios</dc:publisher>\n<dc:language>en</dc:language>\n<dc:date>2026</dc:date>\n'
           f'<dc:rights>Copyright \u00a9 2026 {AUTHOR}. All rights reserved.</dc:rights>\n'
           '<meta property="dcterms:modified">2026-12-27T00:00:00Z</meta>\n<meta name="cover" content="cover-img" />\n'
           f'</metadata>\n<manifest>\n{manifest}</manifest>\n<spine toc="ncx">\n{spine}</spine>\n'
           '<guide><reference type="toc" title="Contents" href="nav.xhtml" /><reference type="text" title="Start Reading" href="ch01.xhtml" /></guide>\n'
           '</package>\n')
    container = ('<?xml version="1.0" encoding="utf-8"?>\n<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">'
                 '<rootfiles><rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml" /></rootfiles></container>\n')
    if os.path.exists(path):
        os.remove(path)
    fixed = (2026, 12, 27, 0, 0, 0)

    def put(z, name, data, comp=zipfile.ZIP_DEFLATED):
        zi = zipfile.ZipInfo(name, fixed)
        zi.compress_type = comp
        z.writestr(zi, data)
    with zipfile.ZipFile(path, 'w') as z:
        put(z, 'mimetype', 'application/epub+zip', zipfile.ZIP_STORED)
        put(z, 'META-INF/container.xml', container)
        put(z, 'OEBPS/content.opf', opf)
        put(z, 'OEBPS/toc.ncx', ncx)
        put(z, 'OEBPS/style.css', EPUB_CSS)
        put(z, 'OEBPS/cover.jpg', open(os.path.join(COVERS, f'cover-{slug}.jpg'), 'rb').read(), zipfile.ZIP_STORED)
        for name, content, *_ in files:
            put(z, 'OEBPS/' + name, content)


# ============================================================ KDP wrap cover
def build_cover(meta, work, n_pages, path):
    slug = meta['slug']
    cfg = BOOKS[slug]
    spine = n_pages * 0.002252
    bleed = 0.125
    W = bleed + 6 + spine + 6 + bleed
    H = 9 + 2 * bleed
    import math
    WR = math.ceil(W * 96) / 96          # Chromium lays pages out on whole CSS pixels
    # back panel art: the cover art without text, blurred
    art = Image.open(os.path.join(COVERS, f'art-{slug}.jpg')).convert('RGB')
    tw, th = 1200, round(1200 * H / (6 + bleed))
    s = max(tw / art.width, th / art.height)
    art = art.resize((round(art.width * s), round(art.height * s)), Image.LANCZOS)
    l, t = (art.width - tw) // 2, (art.height - th) // 2
    art = art.crop((l, t, l + tw, t + th)).filter(ImageFilter.GaussianBlur(18))
    art_path = os.path.join(work, 'back-art.jpg')
    art.save(art_path, quality=88)
    blurb = open(os.path.join(BOOKS_DIR, slug, 'blurb.md'), encoding='utf-8').read()
    desc, learn = blurb_parts(blurb)
    paras = ''.join(f'<p{" class=lead" if i == 0 else ""}>{esc(smart_title(p))}</p>' for i, p in enumerate(desc))
    lis = ''.join(f'<li>{esc(smart_title(x))}</li>' for x in learn)
    spine_txt = ''
    if n_pages >= 100:
        spine_txt = (f'<div class="sp"><span class="st">{esc(meta["title"])}</span><span class="sa">{AUTHOR.upper()}</span></div>')
    acc = cfg['acc']
    acc_sp = cfg['acc']
    css = font_css() + f"""
@page{{size:{WR:.5f}in {H:.4f}in;margin:0}}
body{{margin:0;font-family:'Book Serif';}}
.wrap{{position:relative;width:{WR:.5f}in;height:{H:.4f}in;overflow:hidden}}
.back{{position:absolute;left:0;top:0;width:{bleed + 6:.4f}in;height:{H:.4f}in;background:url('file://{art_path}') center/cover}}
.back .veil{{position:absolute;inset:0;background:{cfg['back_bg']}}}
.back .txt{{position:absolute;left:{bleed + 0.55:.4f}in;width:4.9in;top:{bleed + 0.55:.4f}in;color:{cfg['back_ink']};font-size:11.2pt;line-height:1.42}}
.back .kick{{font-family:'Cover Sans';font-weight:600;font-size:8.5pt;letter-spacing:0.18em;color:{acc};margin-bottom:0.16in}}
.back .txt p{{margin:0 0 0.62em;text-align:left}}
.back .txt p.lead{{font-size:15pt;line-height:1.3;font-style:italic;margin-bottom:0.75em}}
.back .txt h3{{font-family:'Cover Sans';font-size:8.5pt;font-weight:600;letter-spacing:0.16em;margin:1.1em 0 0.45em;color:{acc}}}
.back .txt ul{{margin:0;padding-left:1.1em;font-size:10.4pt;line-height:1.36}}
.back .txt li{{margin-bottom:0.28em}}
.back .imp{{position:absolute;left:{bleed + 0.55:.4f}in;bottom:{bleed + 0.5:.4f}in;color:{cfg['back_ink']};font-size:9.5pt}}
.back .imp .p{{font-family:'Cover Sans';font-weight:600;letter-spacing:0.16em;font-size:8pt;margin-bottom:3pt}}
.spine{{position:absolute;left:{bleed + 6:.4f}in;top:0;width:{spine:.4f}in;height:{H:.4f}in;background:{cfg['ink']};color:#fff}}
.sp{{position:absolute;left:50%;top:50%;width:{H - 2 * bleed - 1.1:.4f}in;transform:translate(-50%,-50%) rotate(90deg);display:flex;justify-content:space-between;align-items:center;white-space:nowrap;font-family:'Cover Sans'}}
.sp .st{{font-size:{min(12, spine * 72 * 0.45):.2f}pt;font-weight:800;letter-spacing:0.02em}}
.sp .sa{{font-size:{min(9, spine * 72 * 0.34):.2f}pt;font-weight:600;letter-spacing:0.14em;color:{acc_sp}}}
.front{{position:absolute;left:{bleed + 6 + spine:.4f}in;top:0;width:{WR - bleed - 6 - spine:.5f}in;height:{H:.4f}in;overflow:hidden}}
.front img{{width:100%;height:100%;object-fit:cover;display:block}}
"""
    body = (f'<div class="wrap"><div class="back"><div class="veil"></div><div class="txt"><div class="kick">THE SPARK STUDIOS AI LIBRARY</div>{paras}<h3>WHAT YOU WILL LEARN</h3><ul>{lis}</ul></div>'
            f'<div class="imp"><div class="p">{PUBLISHER.upper()}</div><div>{SITE}</div></div></div>'
            f'<div class="spine">{spine_txt}</div>'
            f'<div class="front"><img src="file://{COVERS}/cover-{slug}.jpg" alt="" /></div></div>')
    render(f'<!doctype html><html lang="en"><head><meta charset="utf-8" /><style>{css}</style></head><body>{body}</body></html>', path)
    with pikepdf.open(path, allow_overwriting_input=True) as p:
        assert len(p.pages) == 1, len(p.pages)
        p.docinfo['/Title'] = meta['title'] + ' (paperback cover)'
        p.docinfo['/Author'] = AUTHOR
        p.docinfo['/Creator'] = 'Spark Studios'
        p.docinfo['/Producer'] = 'Spark Studios'
        pg = p.pages[0]
        assert abs(float(pg.MediaBox[3]) - H * PT) < 0.05 and float(pg.MediaBox[2]) >= W * PT - 0.05, list(pg.MediaBox)
        pg.MediaBox = pikepdf.Array([0, 0, round(W * PT, 3), round(H * PT, 3)])   # trims < 1 px of right bleed
        for box in ('/CropBox', '/TrimBox', '/BleedBox', '/ArtBox'):
            if box in pg.obj:
                del pg.obj[box]
        mb = [float(x) for x in pg.MediaBox]
        p.save(path)
    return dict(width_in=W, height_in=H, spine_in=spine, mediabox_in=[round(x / PT, 4) for x in mb])


def blurb_parts(blurb):
    secs = re.split(r'^## ', blurb, flags=re.M)
    desc = learn = None
    kws = []
    for s in secs[1:]:
        head, _, body = s.partition('\n')
        h = head.lower()
        if 'description' in h:
            desc = [p.strip() for p in body.strip().split('\n\n') if p.strip()]
        elif 'learn' in h or 'bullets' in h:
            learn = [l[2:].strip() for l in body.strip().split('\n') if l.startswith('- ')]
        elif 'keyword' in h:
            kws = [re.sub(r'^\d+\.\s*', '', l).strip() for l in body.strip().split('\n') if l.strip()]
    blurb_parts.kws = kws
    return desc, learn


def build_listing(meta, path, info):
    slug = meta['slug']
    blurb = open(os.path.join(BOOKS_DIR, slug, 'blurb.md'), encoding='utf-8').read()
    desc, learn = blurb_parts(blurb)
    fix = LISTING[slug]['keyword_fix']
    kws = [fix.get(k, k) for k in blurb_parts.kws][:7]
    cover_sub = COVER_SUBTITLES.get(slug)
    lines = [f'Title: {meta["title"]}', f'Subtitle: {meta["subtitle"]}', f'Author: {AUTHOR}', 'Publisher: Spark Studios',
             'Language: English', '']
    if cover_sub and cover_sub != meta['subtitle']:
        lines += ['Note: the front cover image shows a different subtitle ("%s"). KDP expects the listing subtitle to match '
                  'the cover; choose one subtitle and use it on the cover, title page and listing.' % cover_sub, '']
    lines += ['Description:', '']
    lines += '\n\n'.join(desc).split('\n') + ['', 'What you will learn:', ''] + ['- ' + x for x in learn]
    lines += ['', 'Keywords (7):'] + [f'{i + 1}. {k}' for i, k in enumerate(kws)]
    lines += ['', 'Categories (BISAC):'] + ['- ' + c for c in LISTING[slug]['categories']]
    lines += ['', 'Paperback details:', f'- Trim size: 6 x 9 in, no bleed, black and white interior on white paper',
              f'- Interior pages: {info["kdp_pages"]}',
              f'- Cover PDF: {info["cover"]["width_in"]:.4f} x {info["cover"]["height_in"]:.4f} in, spine {info["cover"]["spine_in"]:.4f} in',
              f'- Margins: inside {info["gutter"][0]:.3f} in, outside {info["gutter"][1]:.3f} in, top 0.8 in, bottom 0.85 in', '']
    open(path, 'w', encoding='utf-8').write('\n'.join(lines))


COVER_SUBTITLES = {'simply': 'A Plain-Words Guide for Everyone', 'beginners': 'Your Step-by-Step Start with AI Tools',
                   'pros': 'Agents, Automation and Quality at Scale'}   # as drawn by ../covers/cover.py


def sha(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('books', nargs='*', default=list(BOOKS))
    ap.add_argument('--out', default=os.path.join(HERE, 'out'))
    a = ap.parse_args()
    report = {}
    for slug in a.books:
        print('==', slug)
        meta = load_book(slug)
        out = os.path.join(a.out, slug)
        work = os.path.join(a.out, '_work', slug)
        os.makedirs(os.path.join(out, 'kdp'), exist_ok=True)
        os.makedirs(work, exist_ok=True)
        dpdf, dinfo = build_edition(meta, work, 'digital')
        dpdf.save(os.path.join(out, 'digital.pdf'), compress_streams=True, object_stream_mode=pikepdf.ObjectStreamMode.generate)
        kpdf, kinfo = build_edition(meta, work, 'kdp')
        kpdf.save(os.path.join(out, 'kdp', 'interior.pdf'), compress_streams=True)
        build_epub(meta, os.path.join(out, 'book.epub'))
        cov = build_cover(meta, work, kinfo['pages'], os.path.join(out, 'kdp', 'cover.pdf'))
        build_listing(meta, os.path.join(out, 'kdp', 'listing.txt'),
                      dict(kdp_pages=kinfo['pages'], cover=cov, gutter=meta['gutter']['kdp']))
        r = dict(digital_pages=dinfo['pages'], kdp_pages=kinfo['pages'], cover=cov, gutter=meta['gutter']['kdp'],
                 toc_digital=dinfo['pages_map'], toc_kdp=kinfo['pages_map'])
        for f in ['digital.pdf', 'book.epub', 'kdp/interior.pdf', 'kdp/cover.pdf']:
            p = os.path.join(out, f)
            r[f] = dict(bytes=os.path.getsize(p), sha256=sha(p))
        report[slug] = r
        print(json.dumps(r, indent=1))
    json.dump(report, open(os.path.join(a.out, 'report.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
