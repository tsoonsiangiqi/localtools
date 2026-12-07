"""Final pass over every HTML page: brand/URL, Open Graph + Twitter cards, robots meta, preconnect hints.
Idempotent. Run last: build_specs -> build_pages -> build_convert -> build_home -> finalize.
"""
import re, pathlib, html as H

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = 'https://pdffoto.com'
BRAND = 'PDFfoto'
OLD = 'https://tsoonsiangiqi.github.io/localtools'
OG_IMG = SITE + '/og-image.png'
NEEDS_CDN = ('initIdPhoto', 'initConverter', 'background-removal')

count = 0
for p in ROOT.rglob('*.html'):
    if any(part in ('scripts', 'data', '.git') for part in p.parts):
        continue
    s = p.read_text()
    o = s
    s = s.replace('<a class="logo" href="index.html">PDF<span>foto</span></a>', '<a class="logo" href="index.html"><img src="favicon.svg" alt="PDFfoto logo" width="30" height="30">PDF<span>foto</span></a>')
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
    if any(k in s for k in NEEDS_CDN):
        block.append('<link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin>')
    block.append('<script type="module" src="assets/analytics.js"></script>')
    block.append('<!-- /social -->')
    s = s.replace('</head>', '\n'.join(block) + '\n</head>', 1)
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
