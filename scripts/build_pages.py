"""Generate id-photo.html, passport-photo/index.html and one page per document, plus sitemap.xml and llms.txt.
Run: python3 scripts/build_specs.py && python3 scripts/build_pages.py
"""
import json, pathlib, html, datetime

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = 'https://pdffoto.com'
BRAND = 'PDFfoto'
data = json.loads((ROOT / 'assets/specs.json').read_text())
C = data['countries']
e = html.escape

NAV = '''<header><nav class="nav">
  <a class="logo" href="index.html">PDF<span>foto</span></a>
  <a class="link" href="id-photo.html">Passport &amp; ID Photo ✨</a>
  <a class="link" href="country/">Popular by Country 🌏</a>
  <details class="menu"><summary>Photo tools</summary><div><a href="image-converter.html">Image Converter</a><a href="remove-background.html">Remove Background</a><a href="compress-image.html">Compress Image</a><a href="resize-image.html">Resize Image</a><a href="add-watermark-to-photo.html">Add Watermark to Photo</a><a href="remove-objects.html">Remove Objects</a></div></details>
  <details class="menu"><summary>PDF tools</summary><div><a href="jpg-to-pdf.html">JPG to PDF</a><a href="word-to-pdf.html">Word to PDF</a><a href="pdf-to-jpg.html">PDF to JPG</a><a href="merge-pdf.html">Merge PDF</a><a href="compress-pdf.html">Compress PDF</a><a href="split-pdf.html">Split PDF</a><a href="sign-pdf.html">Sign PDF</a><a href="organize-pdf.html">Organize PDF</a><a href="rotate-pdf.html">Rotate PDF</a><a href="add-page-numbers-pdf.html">Add Page Numbers</a><a href="watermark-pdf.html">Add Watermark</a><a href="pdf-to-text.html">PDF to Text</a></div></details>
  <details class="menu"><summary>Calculators</summary><div><a href="calc/percentage-calculator.html">Percentage</a><a href="calc/age-calculator.html">Age</a><a href="calc/days-between-dates.html">Days Between Dates</a><a href="calc/bmi-calculator.html">BMI</a><a href="calc/loan-calculator.html">Loan &amp; Mortgage</a><a href="calc/compound-interest-calculator.html">Compound Interest</a><a href="calc/discount-calculator.html">Discount</a><a href="calc/tip-calculator.html">Tip &amp; Split Bill</a><a href="calc/hours-calculator.html">Work Hours</a><a href="calc/">All calculators</a></div></details>
  <a class="link" href="my-files.html">My Files</a>
  <button class="btn small" data-install hidden style="margin-left:auto">⬇ Install app</button>
</nav></header>'''

FOOT = f'''<footer>© {BRAND} · All processing happens in your browser · <a href="privacy.html">Privacy</a> · <a href="terms.html">Terms &amp; Copyright</a> · <a href="about.html">About</a> · <a href="contact.html">Contact</a> ·
Photo specs based on <a href="https://github.com/BlondDev-Art/passport-photo-specs">passport-photo-specs</a> (MIT) with our corrections</footer>'''

TOOL = '''
  <div class="drop" id="drop">
    <strong>Drop a front-facing photo here, or click to choose</strong>
    <span style="color:var(--muted)">Face the camera · even light · shoulders visible · works with phone selfies</span>
  </div>
  <input type="file" id="file" accept="image/*" hidden>

  <div class="panel" style="margin-top:16px">
    <div class="row">
      <label class="opt">Country
        <input id="csearch" placeholder="Type to search…" style="font-size:15px;padding:7px 10px;border:1px solid var(--line);border-radius:8px;width:150px">
        <select id="country" style="padding:7px;border-radius:8px;max-width:260px"></select></label>
    </div>
    <h3 style="margin:14px 0 8px">Document</h3>
    <div class="sizes" id="docs"></div>
    <div id="specinfo" style="margin-top:14px;font-size:14px;background:#fafbff;border:1px solid var(--line);border-radius:12px;padding:12px 14px"></div>
  </div>

  <div class="panel" id="work" hidden>
    <div class="status" id="status"></div>
    <div class="bar"><i id="bar"></i></div>
    <h3>Background</h3>
    <div class="row" id="colors"></div>
    <h3>Adjust</h3>
    <div class="row">
      <label class="opt">Zoom <input type="range" id="zoom" min="70" max="140" value="100"></label>
      <label class="opt">Up / down <input type="range" id="dy" min="-25" max="25" value="0"></label>
      <label class="opt">Left / right <input type="range" id="dx" min="-25" max="25" value="0"></label>
      <label class="opt"><input type="checkbox" id="guides" checked> Head guides</label>
      <button class="btn ghost small" id="reset">Auto</button>
    </div>
    <div class="preview" style="margin-top:16px">
      <figure><canvas id="photo" style="display:block;margin:auto;max-width:100%;max-height:420px"></canvas><figcaption id="cap">Photo</figcaption></figure>
      <figure><canvas id="sheet" style="display:block;width:100%"></canvas><figcaption id="sheetcap"></figcaption></figure>
    </div>
    <p class="center" style="margin-top:16px">
      <button class="btn" id="dl1">Download digital photo</button>
      <button class="btn" id="dl2">Download 4×6 print sheet</button>
    </p>
    <p class="stat">Always check the latest official rules before submitting. We can't guarantee acceptance by any authority.</p>
  </div>
  <div class="ad-slot"><!-- ADSENSE ad unit --> Ad</div>'''


def page(path, title, desc, h1, sub, content, preset='', jsonld=None):
    depth = path.count('/')
    base = '../' * depth
    ld = f'<script type="application/ld+json">{json.dumps(jsonld, ensure_ascii=False)}</script>' if jsonld else ''
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
{f'<base href="{base}">' if base else ''}
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{SITE}/{path}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="manifest" href="manifest.json">
<meta name="theme-color" content="#4f46e5">
<link rel="stylesheet" href="assets/style.css">
<!-- ADSENSE: paste your AdSense <script> here after approval -->
{ld}
</head>
<body>
{NAV}
<main>
  <p class="center"><span class="badge">🔒 Your photo never leaves your device · 100% free</span></p>
  <h1>{e(h1)}</h1>
  <p class="sub">{sub}</p>
{TOOL}
{content}
</main>
{FOOT}
<script type="module">
import {{ initIdPhoto }} from './assets/idphoto.js';
initIdPhoto({json.dumps(preset)});
</script>
</body>
</html>
'''


def label(c, d):
    n = d['name']
    short = {'us': 'US', 'uk': 'UK', 'uae': 'UAE'}.get(c['id'], c['name'])
    return n if (c['name'].lower() in n.lower() or short.lower() in n.lower().split()) else f"{c['name']} {n}"


def faq(items):
    return {'@context': 'https://schema.org', '@type': 'FAQPage',
            'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in items]}


pages = []

# ---- generic tool page ----
howto = '''<section class="content">
  <h2>How to make a passport photo at home</h2>
  <ol>
    <li>Choose your country and document — we fill in the official size, background and head height.</li>
    <li>Stand about 1 m from a wall in even light, face the camera, neutral expression. A phone photo is fine.</li>
    <li>Upload it. AI removes the background on your device and frames your head to the official proportions.</li>
    <li>Download the digital photo for online applications, or the 4×6" sheet and print it at any photo kiosk for a few cents.</li>
  </ol>
  <h2>Supported countries</h2>
  <p>''' + ' · '.join(f'<a href="passport-photo/#{c["id"]}">{c["flag"]} {e(c["name"])}</a>' for c in C) + '''</p>
  <h2>FAQ</h2>
  <h3>Is it really free?</h3><p>Yes. No sign-up, no watermark.</p>
  <h3>Is my photo uploaded?</h3><p>No. Background removal runs inside your browser, so your face never leaves your device.</p>
  <h3>Will my photo be accepted?</h3><p>We follow published size and background rules, but every authority decides for itself. Check the official link shown for your country.</p>
</section>'''
pages.append(('id-photo.html', page('id-photo.html',
    f'Passport Photo Maker Online Free – Passport Size Photo for {data["meta"]["countries"]} Countries | {BRAND}',
    f'Free passport, visa and ID photo maker for {data["meta"]["countries"]} countries and {data["meta"]["documents"]} documents. Official sizes, AI background removal, 4x6 print sheet. Your photo is never uploaded.',
    'Passport & ID Photo Maker', f'Pick your country — we apply the official size automatically. {data["meta"]["countries"]} countries, {data["meta"]["documents"]} documents.',
    howto, '', faq([('Is the passport photo maker free?', 'Yes, free with no sign-up and no watermark.'),
                    ('Is my photo uploaded to a server?', 'No. All processing happens in your browser.')]))))

# ---- directory ----
rows = []
for c in C:
    links = ''.join(f'<li><a href="passport-photo/{d["slug"]}.html">{e(d["name"])}</a> — {d["widthMm"]}×{d["heightMm"]} mm</li>' for d in c['documents'])
    rows.append(f'<h3 id="{c["id"]}">{c["flag"]} {e(c["name"])}</h3><ul>{links}</ul>')
dir_content = '<section class="content"><h2>Passport, visa &amp; ID photo sizes by country</h2>' + ''.join(rows) + '</section>'
pages.append(('passport-photo/index.html', page('passport-photo/index.html',
    f'Passport Photo Size by Country – {data["meta"]["documents"]} Documents | {BRAND}',
    f'Official passport, visa and ID photo sizes for {data["meta"]["countries"]} countries in mm and pixels, with a free maker for each.',
    'Passport Photo Size by Country', 'Find your document, then make the photo right here — free and private.', dir_content)))

# ---- one page per document ----
for c in C:
    for d in c['documents']:
        L = label(c, d)
        w, h = d['widthMm'], d['heightMm']
        inch = f'{w/25.4:.2f}×{h/25.4:.2f} in'
        others = ''.join(f'<li><a href="passport-photo/{o["slug"]}.html">{e(label(c, o))}</a> ({o["widthMm"]}×{o["heightMm"]} mm)</li>' for o in c['documents'] if o is not d)
        reqs = ''.join(f'<li>{e(r)}</li>' for r in d['requirements'])
        off = f'<p>Official source: <a href="{c["official"]}" rel="noopener">{e(c["official"])}</a>. Rules change — always double-check before you apply.</p>' if c['official'] else '<p>Rules change — always double-check with the issuing authority before you apply.</p>'
        cm = f'{w/10:g} × {h/10:g} cm'
        q = [(f'What is the {L} photo size?', f'{w} × {h} mm ({cm}, {inch}); {d["widthPx"]} × {d["heightPx"]} pixels for digital use.'),
             (f'What background is required for a {L} photo?', d['background'] + '.'),
             (f'What is the {L} photo size in cm and inches?', f'{cm}, which is {inch}.'),
             (f'How big should the head be in a {L} photo?', f'About {d["headMm"]} mm from chin to the top of the head. The tool shows head guides and frames your face to this size.')]
        rl = ' '.join(d['requirements']).lower()
        gl = next((r for r in d['requirements'] if 'glasses' in r.lower()), None)
        if gl:
            extra = gl[len('No glasses'):].strip(' ()') if gl.startswith('No glasses') else ''
            ans = ('No. Glasses are not allowed' + (f' ({extra})' if extra else '') + '. Take them off before the photo.') if gl.startswith('No glasses') else gl.rstrip('.') + '.'
            q.append((f'Can I wear glasses in a {L} photo?', ans))
        import re as _re
        mm_ = _re.search(r'within the (?:last|past) (\d+) months?', rl)
        if mm_:
            q.append((f'How recent must a {L} photo be?', f'It must have been taken within the last {mm_.group(1)} months.'))
        q.append((f'Can I make a {L} photo at home for free?', 'Yes. Upload a phone photo; the tool removes the background, crops to the official size and creates a printable 4x6 sheet, all in your browser.'))
        faqhtml = ''.join(f'<h3>{e(a)}</h3><p>{e(b)}</p>' for a, b in q)
        content = f'''<section class="content">
  <p class="answer"><b>Quick answer:</b> {e(L)} photo: {w} × {h} mm ({cm}), {d["widthPx"]} × {d["heightPx"]} px, {e(d["background"].lower())} background, head about {d["headMm"]} mm.</p>
  <h2>{e(L)} photo size and requirements</h2>
  <table style="border-collapse:collapse;width:100%;font-size:15px">
    <tr><td style="padding:6px 0"><b>Photo size</b></td><td>{w} × {h} mm ({inch})</td></tr>
    <tr><td style="padding:6px 0"><b>Digital size</b></td><td>{d["widthPx"]} × {d["heightPx"]} pixels</td></tr>
    <tr><td style="padding:6px 0"><b>Background</b></td><td>{e(d["background"])}</td></tr>
    <tr><td style="padding:6px 0"><b>Head height (chin to crown)</b></td><td>about {d["headMm"]} mm</td></tr>
  </table>
  <h3>Requirements</h3><ul>{reqs}</ul>
  {off}
  <h2>How to take a {e(L)} photo at home</h2>
  <ol><li>Use a phone or camera at eye level, about 1 m away, in soft daylight.</li>
  <li>Look straight at the camera with a neutral expression and both eyes open.</li>
  <li>Upload above — the size, background ({e(d["bgColorLabel"])}) and framing are already set for {e(L)}.</li>
  <li>Download the digital file for online forms, or print the 4×6" sheet.</li></ol>
  <h2>FAQ</h2>
  {faqhtml}
  {f"<h2>Other {e(c['name'])} photo sizes</h2><ul>{others}</ul>" if others else ''}
  <p><a href="passport-photo/">← All countries</a></p>
</section>'''
        ld = [faq(q), {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': 'Passport photo', 'item': f'{SITE}/passport-photo/'},
            {'@type': 'ListItem', 'position': 2, 'name': L, 'item': f'{SITE}/passport-photo/{d["slug"]}.html'}]}]
        path = f'passport-photo/{d["slug"]}.html'
        pages.append((path, page(path, f'{L} Photo Size {w}×{h} mm – Free Online Maker | {BRAND}',
            f'Make a {L} photo online for free: {w}×{h} mm, {d["background"].lower()} background. Official size, AI background removal, 4x6 print sheet. No upload, no sign-up.',
            f'{L} Photo', f'{w} × {h} mm · {d["widthPx"]}×{d["heightPx"]} px · {e(d["bgColorLabel"])} background — set automatically.',
            content, d['slug'], ld)))

(ROOT / 'passport-photo').mkdir(exist_ok=True)
for p, s in pages:
    (ROOT / p).write_text(s)

# ---- sitemap ----
static = ['', 'remove-background.html', 'compress-image.html', 'merge-pdf.html', 'jpg-to-pdf.html', 'pro.html', 'privacy.html', 'terms.html']
today = datetime.date.today().isoformat()
urls = static + [p.replace('index.html', '') for p, _ in pages]
(ROOT / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
    ''.join(f'  <url><loc>{SITE}/{u}</loc><lastmod>{today}</lastmod></url>\n' for u in urls) + '</urlset>\n')

# ---- llms.txt (for AI search engines) ----
top = ['us', 'uk', 'canada', 'australia', 'india', 'schengen', 'china', 'malaysia', 'singapore', 'philippines', 'indonesia', 'japan']
lines = [f'# {BRAND}', '', f'> Free, private image and PDF tools that run entirely in the browser. Includes a passport, visa and ID photo maker for {data["meta"]["countries"]} countries ({data["meta"]["documents"]} documents) with official sizes, AI background removal and printable 4x6 sheets. Photos are never uploaded.', '',
         '## Passport photo sizes', f'- [All countries]({SITE}/passport-photo/)']
for cid in top:
    c = next(x for x in C if x['id'] == cid)
    for d in c['documents'][:2]:
        lines.append(f'- [{label(c, d)}]({SITE}/passport-photo/{d["slug"]}.html): {d["widthMm"]}x{d["heightMm"]} mm, {d["widthPx"]}x{d["heightPx"]} px, {d["bgColorLabel"]} background')
lines += ['', '## Other tools', f'- [Remove background]({SITE}/remove-background.html)', f'- [Compress image]({SITE}/compress-image.html)',
          f'- [Merge PDF]({SITE}/merge-pdf.html)', f'- [JPG to PDF]({SITE}/jpg-to-pdf.html)']
(ROOT / 'llms.txt').write_text('\n'.join(lines) + '\n')
print(len(pages), 'pages written')
