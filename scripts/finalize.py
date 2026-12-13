"""Final pass over every HTML page: brand/URL, Open Graph + Twitter cards, robots meta, preconnect hints.
Idempotent. Run last: build_specs -> build_pages -> build_convert -> build_home -> finalize.
"""
import re, pathlib, html as H

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = 'https://pdffoto.com'
BRAND = 'PDFfoto'
OLD = 'https://tsoonsiangiqi.github.io/localtools'
OG_IMG = SITE + '/og-image.png'
ADS_TAG = '<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-8168350672069697" crossorigin="anonymous"></script>'
NEEDS_CDN = ('initIdPhoto', 'initConverter', 'background-removal')

import json
import sys
sys.path.insert(0, str(ROOT / 'scripts'))
from lang_meta import HTML_LANG as HL  # noqa: E402
LN = {'en': 'EN', 'zh': '中文', 'ms': 'BM', 'th': 'ไทย', 'ko': '한국어', 'es': 'ES', 'pt': 'PT', 'id': 'ID', 'fr': 'FR', 'de': 'DE'}
LFULL = {'en': 'English', 'zh': '中文', 'ms': 'Bahasa Melayu', 'th': 'ไทย', 'ko': '한국어', 'es': 'Español', 'pt': 'Português', 'id': 'Bahasa Indonesia', 'fr': 'Français', 'de': 'Deutsch'}
_h = json.loads((ROOT / 'data/hreflang.json').read_text()) if (ROOT / 'data/hreflang.json').exists() else {}
GROUPS = {}
for en, langs in _h.items():
    g = {'en': en, **langs}
    for path in g.values():
        GROUPS[path] = g
def url_of(path):
    return SITE + '/' + path.replace('index.html', '')
count = 0
for p in ROOT.rglob('*.html'):
    if any(part in ('scripts', 'data', '.git') for part in p.parts):
        continue
    s = p.read_text()
    o = s
    s = s.replace('<a class="logo" href="index.html">PDF<span>foto</span></a>', '<a class="logo" href="index.html"><img src="favicon.svg" alt="PDFfoto logo" width="30" height="30"><b class="wm">PDF<span>foto</span></b></a>')
    s = re.sub(r'(<img src="favicon.svg" alt="PDFfoto logo" width="30" height="30">)PDF<span>foto</span>', r'\1<b class="wm">PDF<span>foto</span></b>', s)
    s = s.replace(OLD, SITE).replace('Local<span>Tools</span>', 'PDF<span>foto</span>').replace('LocalTools', BRAND)
    s = s.replace('https://github.com/tsoonsiangiqi/localtools', 'https://github.com/tsoonsiangiqi/localtools')  # repo URL unchanged
    title = re.search(r'<title>(.*?)</title>', s, re.S)
    desc = re.search(r'<meta name="description" content="(.*?)">', s)
    canon = re.search(r'<link rel="canonical" href="(.*?)">', s)
    rel = p.relative_to(ROOT).as_posix()
    url = canon.group(1) if canon else SITE + '/' + ('' if rel == 'index.html' else rel)
    # strip previously generated social block, then re-add
    s = re.sub(r'\n?<!-- social -->.*?<!-- /social -->', '', s, flags=re.S)
    s = re.sub(r'\n<meta property="og:(title|description)" content=".*?">', '', s)
    noindex = 'name="robots" content="noindex"' in s
    t = title.group(1) if title else BRAND
    d = desc.group(1) if desc else ''
    block = ['<!-- social -->']
    if not noindex:
        block.append('<meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1">')
    block += [f'<meta property="og:type" content="website">', f'<meta property="og:site_name" content="{BRAND}">',
              f'<meta property="og:url" content="{url}">', f'<meta property="og:title" content="{t}">',
              f'<meta property="og:description" content="{d}">', f'<meta property="og:image" content="{OG_IMG}">',
              '<meta property="og:image:width" content="1200">', '<meta property="og:image:height" content="630">',
              '<meta name="twitter:card" content="summary_large_image">', f'<meta name="twitter:title" content="{t}">',
              f'<meta name="twitter:description" content="{d}">', f'<meta name="twitter:image" content="{OG_IMG}">',
              '<link rel="apple-touch-icon" href="icon-180.png">', '<link rel="icon" type="image/png" sizes="32x32" href="icon-32.png">']
    g = GROUPS.get(rel)
    if g:
        for k, path in g.items():
            block.append(f'<link rel="alternate" hreflang="{HL[k]}" href="{url_of(path)}">')
        block.append(f'<link rel="alternate" hreflang="x-default" href="{url_of(g["en"])}">')
    # language switcher in the nav
    s = re.sub(r'<span class="langs">.*?</span>\n?', '', s, flags=re.S)
    s = re.sub(r'<details class="menu langs">.*?</details>\n?', '', s, flags=re.S)
    targets = g or {'en': 'index.html', **{k: f'{k}/index.html' for k in ('zh', 'ms', 'th', 'ko')}}
    cur = rel.split('/')[0] if rel.split('/')[0] in LN else 'en'
    sw = ''.join(f'<a href="{targets[k].replace("index.html", "") or "./"}" hreflang="{HL[k]}"{" class=\"on\"" if k == cur else ""}>{LFULL[k]}</a>' for k in LN if k in targets)
    # (language switcher removed at the owner's request; localized pages stay reachable via hreflang + sitemap)
    if any(k in s for k in NEEDS_CDN):
        block.append('<link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin>')
    if rel == 'index.html':
        block.append('<meta name="p:domain_verify" content="cabb40ab03e667123961d2e48a4474ed"/>')  # Pinterest website claim
    block.append('<script type="module" src="assets/analytics.js"></script>')
    block.append('<!-- /social -->')
    s = s.replace('</head>', '\n'.join(block) + '\n</head>', 1)
    # Google AdSense (site verification + ads once approved)
    s = s.replace('<!-- ADSENSE: paste your AdSense <script> here after approval -->\n', '').replace('<!-- ADSENSE: paste your AdSense <script> here after approval -->', '')
    if ADS_TAG not in s and rel != '404.html':
        s = s.replace('</head>', ADS_TAG + '\n</head>', 1)
    if s != o:
        p.write_text(s); count += 1
print('finalized', count, 'pages')

# ---- sitemap from every indexable page (built last so nothing overwrites it) ----
import datetime
today = datetime.date.today().isoformat()
urls = []
for p in sorted(ROOT.rglob('*.html')):
    if any(part in ('scripts', 'data', '.git') for part in p.parts) or p.name == '404.html':
        continue
    if 'content="noindex"' in p.read_text():
        continue
    rel = p.relative_to(ROOT).as_posix()
    rel = '' if rel == 'index.html' else rel.replace('/index.html', '/')
    prio = '1.0' if rel == '' else '0.9' if rel in ('id-photo.html', 'image-converter.html') else '0.8' if '/' not in rel else '0.7'
    urls.append(f'  <url><loc>{SITE}/{rel}</loc><lastmod>{today}</lastmod><priority>{prio}</priority></url>')
(ROOT / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + '\n'.join(urls) + '\n</urlset>\n')
print('sitemap', len(urls), 'urls')
