"""Countries section: country/index.html + country/<id>.html for every country in assets/specs.json.
Each hub: top tasks (researched forms first, then official photo sizes, then everyday tools),
ready-to-use resizer cards, spec table, FAQ and structured data. Run after build_exam.py."""
import json, pathlib, re, sys
from html import escape as e
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from build_pages import NAV, FOOT, SITE, BRAND  # noqa: E402
from country_forms import FORMS  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / 'country'; OUT.mkdir(exist_ok=True)
DATA = json.loads((ROOT / 'assets/specs.json').read_text())
COUNTRIES = [c for c in DATA['countries'] if c['id'] != 'schengen']
SCHENGEN = next((c for c in DATA['countries'] if c['id'] == 'schengen'), None)
EU_SCHENGEN = {'austria', 'belgium', 'croatia', 'czech-republic', 'denmark', 'estonia', 'finland', 'france', 'germany', 'greece', 'hungary', 'iceland', 'italy',
               'latvia', 'lithuania', 'malta', 'netherlands', 'norway', 'poland', 'portugal', 'slovakia', 'slovenia', 'spain', 'sweden', 'switzerland', 'bulgaria', 'romania'}
NAME_FIX = {'us': 'United States', 'uk': 'United Kingdom', 'uae': 'United Arab Emirates', 'bosnia': 'Bosnia and Herzegovina'}

EVERYDAY = [
    ('Compress PDF for online applications', 'Shrink scanned documents to 100 KB, 200 KB, 500 KB or 1 MB for upload limits.', 'compress-pdf.html'),
    ('Scan documents to PDF', 'Turn phone photos of certificates and IDs into one PDF.', 'jpg-to-pdf.html'),
    ('Resize a photo to an exact KB', 'Hit a file-size limit like 50 KB or 200 KB.', 'compress-image.html'),
    ('Change photo background', 'White, blue or red background for ID photos.', 'passport-photo-background-change.html'),
    ('HEIC to JPG', 'Convert iPhone photos so every portal accepts them.', 'convert/heic-to-jpg.html'),
    ('Sign a PDF', 'Add your signature to a form without printing it.', 'sign-pdf.html'),
]


def cname(c):
    return NAME_FIX.get(c['id'], c['name'])


def card(i, s):
    spec = f'{s["w"]}×{s["h"]} px · ' + (f'{s["min"]}–{s["max"]} KB' if s['min'] else f'up to {s["max"]} KB') + ' · JPG'
    return f'''<div class="exam-card" data-slot="{i}">
      <h3>{e(s["label"])}</h3><p class="spec">{spec}</p>
      <div class="drop" tabindex="0" role="button"><strong>{e(s["btn"])}</strong><span style="color:var(--muted)">JPG, PNG or HEIC · photo or scan</span></div>
      <input type="file" accept="image/*,.heic,.heif" hidden>
      <div class="st status"></div>
      <div class="res" hidden><img alt="{e(s["label"])} result"><div class="info"></div><button class="btn ghost dl" type="button">Download again</button></div>
      <p class="spec" style="margin-top:10px">{e(s["note"])}</p>
      <details><summary>Change size</summary>
        <label>Width <input class="w" type="number" min="1" value="{s["w"]}"></label><label>Height <input class="h" type="number" min="1" value="{s["h"]}"></label> px<br>
        <label>Min <input class="mn" type="number" min="0" value="{s["min"]}"></label><label>Max <input class="mx" type="number" min="1" value="{s["max"]}"></label> KB
      </details>
    </div>'''


def main_doc(c):
    docs = c['documents']
    return next((d for d in docs if 'passport' in d['id']), docs[0])


def hub(c):
    n, cid, flag = cname(c), c['id'], c.get('flag', '')
    docs = c['documents']
    md = main_doc(c)
    forms = FORMS.get(cid, [])
    slots = [s for f in forms for s in f.get('slots', [])]
    custom = not slots
    if custom:
        slots = [dict(mode='photo', file='photo', btn='Choose photo', label='Photo for any online form', w=md['widthPx'], h=md['heightPx'], min=0, max=200, flex=True,
                      minW=100, maxW=2400, note=f'Starts at the {n} {md["name"].lower()} photo size. Open “Change size” for your form’s pixels and KB.'),
                 dict(mode='sign', file='signature', btn='Choose signature scan', label='Signature for any online form', w=300, h=100, min=0, max=50, flex=True,
                      minW=100, maxW=2000, note='Sign on white paper with a dark pen, then take a photo.')]
    cfg = {'id': 'country-' + cid, 'name': f'{n} tools', 'slots': [{k: v for k, v in s.items() if k in ('mode', 'file', 'w', 'h', 'min', 'max', 'flex', 'minW', 'maxW')} for s in slots]}

    # ---- top tasks: researched forms, then official photo sizes, then everyday tools (max 10)
    tasks = []
    for f in forms:
        href = f.get('link') or f'country/{cid}.html#forms'
        tasks.append((f['title'], f['desc'], href))
    seen = {t[2] for t in tasks}
    for d in docs:
        if f'passport-photo/{d["slug"]}.html' in seen: continue
        tasks.append((f'{n} {d["name"]} photo', f'{d["widthMm"]}×{d["heightMm"]} mm ({d["widthPx"]}×{d["heightPx"]} px), {d["bgColorLabel"].lower()} background' + (f', up to {d["maxKB"]} KB' if d.get('maxKB') else '') + '.', f'passport-photo/{d["slug"]}.html'))
    if cid in EU_SCHENGEN and SCHENGEN:
        sd = SCHENGEN['documents'][0]
        tasks.append(('Schengen visa photo', f'{sd["widthMm"]}×{sd["heightMm"]} mm for visas to {n} and the Schengen area.', f'passport-photo/{sd["slug"]}.html'))
    for t in EVERYDAY:
        if len(tasks) >= 10: break
        tasks.append(t)
    tasks = tasks[:10]
    tlist = ''.join(f'<li><a href="{h}"><b>{e(t)}</b></a> — {e(dsc)}</li>' for t, dsc, h in tasks)

    rows = ''.join(f'<tr><td><a href="passport-photo/{d["slug"]}.html">{e(d["name"])}</a></td><td>{d["widthMm"]}×{d["heightMm"]} mm</td><td>{d["widthPx"]}×{d["heightPx"]} px</td><td>{e(d["background"])}</td></tr>' for d in docs)
    fblock = ''
    if forms:
        items = []
        for f in forms:
            src = f' <a href="{e(f["src"])}" rel="nofollow noopener" target="_blank" style="font-size:14px">source</a>' if f.get('src') else ''
            more = f' · {f["extra"]}' if f.get('extra') else ''
            link = f' <a href="{f["link"]}">Open →</a>' if f.get('link') else ''
            items.append(f'<li><b>{e(f["title"])}</b>: {e(f["desc"])}{link}{src}{more}</li>')
        fblock = f'<h2 id="forms">{e(n)} online forms and uploads</h2><ul>{"".join(items)}</ul>'

    answer = f'{n} {md["name"].lower()} photo: {md["widthMm"]}×{md["heightMm"]} mm ({md["widthPx"]}×{md["heightPx"]} pixels at 300 DPI), {md["background"].lower()} background.'
    faq = [(f'What is the {n} {md["name"].lower()} photo size?', answer + ' Make it free with the passport photo maker, then download the digital file or a 4×6 inch print sheet.')]
    visa = next((d for d in docs if 'visa' in d['id']), None)
    if visa and visa is not md:
        faq.append((f'What size is the {n} visa photo?', f'{visa["widthMm"]}×{visa["heightMm"]} mm ({visa["widthPx"]}×{visa["heightPx"]} px), {visa["background"].lower()} background.'))
    faq += [f['faq'] for f in forms if f.get('faq')]
    faq += [(f'How do I make a {n} passport photo at home?', 'Stand against a plain light wall in even light, take a phone photo from about 1.5 m away, then open the photo maker, choose ' + n + ' and the document. The background, crop and size are done for you.'),
            (f'How do I shrink a PDF or photo for a {n} online application?', 'Use Compress PDF to reach limits like 200 KB or 1 MB, and Compress Image or the cards above to hit an exact KB size. Nothing is uploaded.'),
            ('Are my photos and documents uploaded?', 'No. Every tool on PDFfoto runs in your browser, so your passport, ID and certificates stay on your device.')]
    faqh = ''.join(f'<h3>{e(q)}</h3><p>{e(a)}</p>' for q, a in faq)
    official = f'<p>Official source: <a href="{e(c["official"])}" rel="nofollow noopener" target="_blank">{e(c["official"])}</a></p>' if c.get('official') else ''

    title = f'{n} Passport Photo Size, Visa Photo & Online Form Tools – Free | PDFfoto'
    desc = f'{n} photo sizes and online application tools in one place: {md["name"].lower()} photo {md["widthMm"]}×{md["heightMm"]} mm' + (f', visa photo {visa["widthMm"]}×{visa["heightMm"]} mm' if visa and visa is not md else '') + (', form photo and signature in the right KB' if forms else '') + ', compress PDF and more. Free, nothing uploaded.'
    url = f'{SITE}/country/{cid}.html'
    ld = [{'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faq]},
          {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
              {'@type': 'ListItem', 'position': 1, 'name': BRAND, 'item': f'{SITE}/'},
              {'@type': 'ListItem', 'position': 2, 'name': 'Popular by Country', 'item': f'{SITE}/country/'},
              {'@type': 'ListItem', 'position': 3, 'name': n, 'item': url}]},
          {'@context': 'https://schema.org', '@type': 'ItemList', 'name': f'Top photo and document tasks in {n}',
           'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': t, 'url': f'{SITE}/{h.split("#")[0]}'} for i, (t, d_, h) in enumerate(tasks)]},
          {'@context': 'https://schema.org', '@type': 'WebPage', 'name': title, 'url': url, 'dateModified': '2026-12-12', 'inLanguage': 'en',
           'about': {'@type': 'Country', 'name': n}}]
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<base href="../">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="manifest" href="manifest.json">
<meta name="theme-color" content="#4f46e5">
<link rel="stylesheet" href="assets/style.css">
<!-- ADSENSE: paste your AdSense <script> here after approval -->
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>
<body>
{NAV}
<main>
  <p class="center"><a class="badge" href="country/" style="text-decoration:none">🌏 Popular by Country</a></p>
  <h1>{flag} {e(n)}: photo sizes &amp; online form tools</h1>
  <p class="sub">Official passport, visa and ID photo sizes for {e(n)}, plus the tools people use most for online applications — free and private.</p>
  <p class="answer"><b>Quick answer:</b> {e(answer)} <a href="passport-photo/{md["slug"]}.html">Make it now →</a></p>
  <section class="content" style="margin-top:0">
    <h2>Top tasks in {e(n)}</h2>
    <ol class="tasks">{tlist}</ol>
  </section>
  <h2 style="margin-top:28px">{"Ready-made sizes for " + e(n) + " forms" if not custom else "Resize a photo or signature for any form"}</h2>
  <div class="exam-grid">{''.join(card(i, s) for i, s in enumerate(slots))}</div>
  <div class="ad-slot"><!-- ADSENSE ad unit --> Ad</div>
  <section class="content">
    <h2>{e(n)} photo sizes</h2>
    <table class="spec-table"><tr><th>Document</th><th>Size</th><th>Pixels (300 DPI)</th><th>Background</th></tr>{rows}</table>
    {official}
    {fblock}
    <h2>FAQ</h2>{faqh}
    <p style="color:var(--muted)">Checked in December 2026. Requirements can change, so compare with the official notice before you submit.</p>
    <h2>Other countries</h2><p><a href="country/">Popular by Country →</a></p>
  </section>
</main>
{FOOT}
<script type="module">
import {{ initExam }} from './assets/exam.js';
initExam({json.dumps(cfg)});
</script>
</body>
</html>
'''


for c in COUNTRIES:
    (OUT / f'{c["id"]}.html').write_text(hub(c))

# ---- index
cards = ''.join(f'<a class="cty" href="country/{c["id"]}.html" data-n="{e(cname(c).lower())}"><span class="fl">{c.get("flag", "")}</span>{e(cname(c))}</a>'
                for c in sorted(COUNTRIES, key=cname))
ld = {'@context': 'https://schema.org', '@type': 'ItemList', 'name': 'Popular by Country: photo sizes and online form tools',
      'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': cname(c), 'url': f'{SITE}/country/{c["id"]}.html'} for i, c in enumerate(sorted(COUNTRIES, key=cname))]}
idx = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<base href="../">
<title>Popular by Country – Photo Sizes &amp; Online Form Tools – {len(COUNTRIES)} Countries | PDFfoto</title>
<meta name="description" content="Pick your country for its official passport, visa and ID photo sizes and the photo, signature and PDF tools people use most for online applications. {len(COUNTRIES)} countries, free, nothing uploaded.">
<link rel="canonical" href="{SITE}/country/">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="manifest" href="manifest.json">
<meta name="theme-color" content="#4f46e5">
<link rel="stylesheet" href="assets/style.css">
<!-- ADSENSE: paste your AdSense <script> here after approval -->
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>
<body>
{NAV}
<main>
  <h1>Popular by Country</h1>
  <p class="sub">Pick your country to see the photo sizes and tools people there use most — every tool opens with that country’s official size and background already set.</p>
  <p class="center"><input id="q" placeholder="Search a country…" style="font-size:17px;padding:10px 14px;border:1px solid var(--line);border-radius:10px;width:min(420px,90%)"></p>
  <div class="cty-grid" id="list">{cards}</div>
</main>
{FOOT}
<script type="module">
import './assets/common.js';
const q = document.getElementById('q');
q.addEventListener('input', () => {{ const v = q.value.trim().toLowerCase(); document.querySelectorAll('.cty').forEach(a => a.hidden = v && !a.dataset.n.includes(v)); }});
</script>
</body>
</html>
'''
(OUT / 'index.html').write_text(idx)

# ---- each photo-size page links back to its country hub
for c in COUNTRIES + ([SCHENGEN] if SCHENGEN else []):
    for d in c['documents']:
        p = ROOT / 'passport-photo' / f'{d["slug"]}.html'
        if not p.exists(): continue
        t = re.sub(r'<!-- hub -->.*?<!-- /hub -->', '', p.read_text(), flags=re.S)
        target = f'country/{c["id"]}.html' if c['id'] != 'schengen' else 'country/'
        label = f'All {cname(c)} photo sizes &amp; online form tools →' if c['id'] != 'schengen' else 'Photo sizes &amp; form tools by country →'
        t = t.replace('<section class="content">', f'<section class="content"><!-- hub --><p><a href="{target}"><b>{label}</b></a></p><!-- /hub -->', 1)
        p.write_text(t)

# ---- India exam pages: breadcrumb under the India hub
for f in ROOT.glob('*-photo-signature-size.html'):
    t = f.read_text()
    t = t.replace('"name": "Form photo & signature resizer", "item": "https://pdffoto.com/form-photo-signature-resizer.html"', '"name": "India", "item": "https://pdffoto.com/country/india.html"')
    t = t.replace('<h2>Other application forms</h2><p><a href="form-photo-signature-resizer.html">All form sizes</a>', '<h2>Other application forms</h2><p><a href="country/india.html">India: all photo sizes &amp; forms</a> · <a href="form-photo-signature-resizer.html">All form sizes</a>')
    f.write_text(t)

# ---- llms.txt
lp = ROOT / 'llms.txt'
t = re.sub(r'\n## Countries\n.*?(?=\n## |\Z)', '', lp.read_text(), flags=re.S)
t += '\n## Countries\n' + f'- [Photo sizes and online form tools by country]({SITE}/country/): {len(COUNTRIES)} countries\n' + ''.join(
    f'- [{cname(c)}]({SITE}/country/{c["id"]}.html): {cname(c)} passport photo {main_doc(c)["widthMm"]}×{main_doc(c)["heightMm"]} mm, visa and ID photo sizes, online form tools\n' for c in sorted(COUNTRIES, key=cname))
lp.write_text(t)
print('country hubs:', len(COUNTRIES))
