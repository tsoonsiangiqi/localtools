"""Search / answer-engine pass, run after finalize. Idempotent.

For every indexable page:
- FAQPage JSON-LD built from the FAQ already visible on the page (h2 FAQ + h3/p pairs), where missing
- BreadcrumbList JSON-LD where missing
- WebPage JSON-LD with dateModified, language and publisher where no dateModified exists
- titles over 65 characters lose the " | PDFfoto" suffix so the keywords are not cut off in results
- a few high-traffic pages get extra visible questions and answers (EXTRA)
"""
import re, json, pathlib, datetime, html as H

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = 'https://pdffoto.com'
TODAY = datetime.date.today().isoformat()
FAQ_H2 = re.compile(r'<h2[^>]*>\s*(FAQ|Frequently asked questions|Common questions|常见问题|常見問題|Soalan lazim|คำถามที่พบบ่อย|자주 묻는 질문|Preguntas frecuentes|Perguntas frequentes|Questions fréquentes|Häufige Fragen|Pertanyaan umum)[^<]*</h2>', re.I)
PUBLISHER = {'@type': 'Organization', 'name': 'PDFfoto', 'url': SITE + '/', 'logo': {'@type': 'ImageObject', 'url': SITE + '/icon-512.png'}}

EXTRA = {
 'jpg-to-pdf.html': [
  ('How do I combine multiple JPG images into one PDF?', 'Add all the images at once, drag them into the order you want, keep "One PDF" selected and click Create PDF. Every image becomes one page of the same PDF.'),
  ('How do I convert JPG to PDF on iPhone or Android?', 'Open this page in Safari or Chrome, tap the box and pick photos from your gallery or Files, then tap Create PDF. The PDF is saved to your downloads; no app is needed.'),
  ('Is this JPG to PDF converter free without sign-up?', 'Yes. It is free, needs no account and adds no watermark.'),
  ('Can I convert JPEG, PNG and HEIC to PDF too?', 'Yes. JPG and JPEG are the same format, and PNG, WebP, GIF, BMP and iPhone HEIC photos work the same way.'),
  ('How do I make the PDF smaller?', 'Images keep their original quality, so the PDF can be large. Run it through Compress PDF afterwards to reach a size such as 1 MB or 200 KB.'),
 ],
 'pdf-to-jpg.html': [
  ('How do I convert a PDF to high-quality JPG?', 'Choose Print (300 DPI) before you drop the PDF. 150 DPI is fine for screens and sharing; 300 DPI gives sharp images for printing.'),
  ('Can I save only one page of a PDF as JPG?', 'Yes. Every page is shown as its own image, so you can download just the page you need, or all pages as a ZIP.'),
  ('How do I convert PDF to JPG on iPhone or Android?', 'Open this page in your phone browser, pick the PDF from Files and download the images. No app or sign-up is needed.'),
  ('Is there a watermark or page limit?', 'No watermark is added, and you do not need an account.'),
 ],
 'organize-pdf.html': [
  ('How do I rearrange PDF pages online for free?', 'Drop the PDF here, drag the page thumbnails into the new order, then click Save PDF. It is free, with no sign-up and no watermark.'),
  ('Can I move a page to the start or end of a PDF?', 'Yes. Drag its thumbnail to the first or last position, or use the ← → buttons to move it one place at a time.'),
  ('Can I rotate or remove pages at the same time?', 'Yes. Use ⟳ to rotate a page and ✕ to delete it, then save once.'),
 ],
 'split-pdf.html': [
  ('How do I split a PDF online for free?', 'Drop the PDF here, choose every page or your own ranges, and download the files. It is free, with no sign-up and no watermark.'),
  ('How do I split a PDF on iPhone or Android?', 'Open this page in your phone browser, pick the PDF from Files and download the parts. No app is needed.'),
 ],
 'merge-pdf.html': [
  ('How do I merge PDF files on iPhone or Android?', 'Open this page in Safari or Chrome, tap the box to pick your PDFs from Files, put them in order and tap Merge PDFs. The combined file is saved to your downloads; no app is needed.'),
  ('Can I change the order of the files?', 'Yes. Use the ↑ and ↓ buttons next to each file before you merge. The PDFs are joined from top to bottom.'),
  ('Does the merged PDF have a watermark?', 'No. The merged file has no watermark and no page limit, and you do not need an account.'),
 ],
 'passport-photo/index.html': [
  ('What is the standard passport photo size?', 'Most countries use 35×45 mm (about 1.4×1.8 inches). The United States and India use 2×2 inches (51×51 mm), and Canada uses 50×70 mm. Pick your country above to get the exact size, head height and background.'),
  ('How many pixels is a 35×45 mm passport photo?', 'At 300 DPI a 35×45 mm photo is 413×531 pixels. Online forms often set their own pixel and KB limits, which the photo maker applies for each document.'),
  ('Can I take a passport photo with my phone?', 'Yes. Stand in front of a plain light wall in even light, ask someone to take the photo from about 1.5 m away, then upload it here. The tool replaces the background and crops it to the official size.'),
  ('How do I print a passport photo at home or at a shop?', 'Download the 4×6 inch print sheet and print it as a normal 4×6 (10×15 cm) photo at a photo kiosk, pharmacy or with your own printer, then cut out the photos.'),
 ],
 'country/index.html': [
  ('Which countries are covered?', '102 countries. Each country page lists the official passport, visa and ID photo sizes plus the online form tools people there use most, such as PDF compression and photo resizing to a KB limit.'),
  ('Are the country pages in my language?', 'Every country whose main language is not English also has a page in its own language, for example Japanese for Japan, Hindi for India and Arabic for the Gulf states. Use the language buttons at the top of each country page.'),
  ('Is it free, and are my photos uploaded?', 'Yes, it is free. All tools run in your browser, so your photos and documents never leave your device.'),
 ],
}


def strip(x):
    return H.unescape(re.sub(r'<[^>]+>', '', x)).strip()


def faq_pairs(s):
    m = FAQ_H2.search(s)
    if not m:
        return []
    rest = s[m.end():]
    out = []
    pos = 0
    pat = re.compile(r'\s*<h3[^>]*>(.*?)</h3>\s*<p[^>]*>(.*?)</p>', re.S)
    while True:
        mm = pat.match(rest, pos)
        if not mm:
            break
        out.append((strip(mm.group(1)), strip(mm.group(2))))
        pos = mm.end()
    return out


def add_extra(s, items):
    if items[0][0] in s:
        return s
    block = ''.join(f'<h3>{H.escape(q)}</h3><p>{H.escape(a)}</p>' for q, a in items)
    m = FAQ_H2.search(s)
    if m:
        rest = s[m.end():]
        pat = re.compile(r'\s*<h3[^>]*>.*?</h3>\s*<p[^>]*>.*?</p>', re.S)
        pos = 0
        while (mm := pat.match(rest, pos)):
            pos = mm.end()
        return s[:m.end() + pos] + block + s[m.end() + pos:]
    return s.replace('</main>', f'<section class="card content"><h2>FAQ</h2>{block}</section>\n</main>', 1)


def ld(obj):
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False) + '</script>'


n = 0
for p in ROOT.rglob('*.html'):
    if any(x in p.parts for x in ('scripts', 'data', '.git', 'node_modules')) or p.name == '404.html':
        continue
    s = p.read_text()
    if 'content="noindex"' in s:
        continue
    o = s
    rel = p.relative_to(ROOT).as_posix()
    s = re.sub(r'\n?<!-- seo -->.*?<!-- /seo -->', '', s, flags=re.S)
    _idl = '<a class="link" href="id-photo.html">Passport &amp; ID Photo ✨</a>'
    if _idl in s and 'href="country/">' not in s.split('</header>')[0]:
        s = s.replace(_idl, _idl + '\n  <a class="link" href="country/">Popular by Country 🌏</a>', 1)
    if rel in EXTRA:
        s = add_extra(s, EXTRA[rel])
        def _sync(m):
            try:
                obj = json.loads(m.group(1))
            except Exception:
                return m.group(0)
            objs = obj if isinstance(obj, list) else [obj]
            for o2 in objs:
                if isinstance(o2, dict) and o2.get('@type') == 'FAQPage':
                    have = {x.get('name') for x in o2.get('mainEntity', [])}
                    for q, a in EXTRA[rel]:
                        if q not in have:
                            o2['mainEntity'].append({'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}})
            return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False) + '</script>'
        s = re.sub(r'<script type="application/ld\+json">(.*?)</script>', _sync, s, flags=re.S)
    canon = re.search(r'<link rel="canonical" href="(.*?)">', s)
    url = canon.group(1) if canon else SITE + '/' + ('' if rel == 'index.html' else rel.replace('index.html', ''))
    lang = (re.search(r'<html lang="([^"]+)"', s) or [None, 'en'])[1]
    t = re.search(r'<title>(.*?)</title>', s, re.S)
    title = strip(t.group(1)) if t else 'PDFfoto'
    h1 = re.search(r'<h1[^>]*>(.*?)</h1>', s, re.S)
    name = strip(h1.group(1)) if h1 else title.split(' | ')[0]
    add = []
    if 'FAQPage' not in s:
        qa = faq_pairs(s)
        if len(qa) >= 2:
            add.append({'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
                {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in qa]})
    if 'BreadcrumbList' not in s and rel != 'index.html':
        items = [('PDFfoto', SITE + '/')]
        parts = rel.split('/')
        if len(parts) > 1 and p.name != 'index.html' and (ROOT / parts[0] / 'index.html').exists():
            sec = (ROOT / parts[0] / 'index.html').read_text()
            sh = re.search(r'<h1[^>]*>(.*?)</h1>', sec, re.S)
            items.append((strip(sh.group(1)) if sh else parts[0], f'{SITE}/{parts[0]}/'))
        items.append((name, url))
        add.append({'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': i + 1, 'name': nm, 'item': u} for i, (nm, u) in enumerate(items)]})
    if 'dateModified' not in s:
        add.append({'@context': 'https://schema.org', '@type': 'WebPage', 'name': name, 'url': url, 'inLanguage': lang,
                    'dateModified': TODAY, 'isPartOf': {'@type': 'WebSite', 'name': 'PDFfoto', 'url': SITE + '/'}, 'publisher': PUBLISHER})
    if t and len(title) > 65:
        raw = t.group(1).strip()
        if raw.endswith('| PDFfoto'):
            raw = raw[:-len('| PDFfoto')].rstrip(' –-|')
        if len(H.unescape(raw)) > 70:   # drop the last " – Free…" tail, keep the keywords at the front
            m2 = re.match(r'(.{30,}?)\s[–—]\s[^–—]*$', raw)
            if m2:
                raw = m2.group(1)
        s = s.replace(t.group(0), '<title>' + raw + '</title>', 1)
    if add:
        s = s.replace('</head>', '<!-- seo -->\n' + '\n'.join(ld(a) for a in add) + '\n<!-- /seo -->\n</head>', 1)
    if s != o:
        p.write_text(s)
        n += 1
print('seo_boost', n, 'pages')

# --- Focus the index: pages Google has never shown (data/noindex.txt) are kept for users but set to noindex,
# dropped from the sitemap, and removed from other pages' hreflang sets.
NOI = ROOT / 'data' / 'noindex.txt'
if NOI.exists():
    noidx = {l.strip() for l in NOI.read_text().splitlines() if l.strip()}
    urls = {SITE + '/' + p for p in noidx}
    k = 0
    for p in ROOT.rglob('*.html'):
        rel = p.relative_to(ROOT).as_posix()
        if rel.startswith(('node_modules/', 'pins/', 'promo/')):
            continue
        key = rel[:-len('index.html')] if rel.endswith('index.html') else rel
        s = o = p.read_text()
        if key in noidx:
            s = re.sub(r'<meta name="robots" content="[^"]*">', '<meta name="robots" content="noindex,follow">', s)
        s = re.sub(r'\s*<link rel="alternate" hreflang="[^"]+" href="([^"]+)">',
                   lambda m: '' if m.group(1) in urls else m.group(0), s)
        if s != o:
            p.write_text(s); k += 1
    sm = ROOT / 'sitemap.xml'
    x = sm.read_text()
    x = re.sub(r'\s*<url><loc>([^<]+)</loc>.*?</url>', lambda m: '' if m.group(1) in urls else m.group(0), x)
    sm.write_text(x)
    print('noindex focus:', len(noidx), 'pages noindexed;', k, 'files touched')
