"""Generate index.html (homepage) with strong internal linking and Organization/WebSite schema."""
import json, pathlib, html, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from build_pages import NAV, FOOT, SITE, BRAND, C, label  # noqa: E402

BADGE = '''<div class="listed-on"><a href="https://fazier.com" target="_blank" rel="noopener"><img src="https://fazier.com/api/v1//public/badges/launch_badges.svg?badge_type=featured&amp;theme=light" alt="Fazier badge" width="182" height="43" loading="lazy"></a></div>'''
from build_convert import PAIRS, NAMES  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
e = html.escape
TOP = ['us', 'india', 'uk', 'canada', 'australia', 'schengen', 'china', 'philippines', 'malaysia', 'singapore',
       'indonesia', 'japan', 'south-korea', 'germany', 'france', 'uae', 'saudi-arabia', 'brazil', 'mexico', 'nigeria']
popular_docs = []
for cid in TOP:
    c = next((x for x in C if x['id'] == cid), None)
    if c:
        d = c['documents'][0]
        popular_docs.append(f'<a href="passport-photo/{d["slug"]}.html">{c["flag"]} {e(label(c, d))} <small>{d["widthMm"]}×{d["heightMm"]} mm</small></a>')
conv = ''.join(f'<a href="convert/{a}-to-{b}.html">{NAMES[a]} → {NAMES[b]}</a>' for a, b in PAIRS[:16])

ld = [
    {'@context': 'https://schema.org', '@type': 'WebSite', 'name': BRAND, 'url': SITE + '/',
     'description': 'Free passport & ID photo maker for 103 countries, image converter, background remover and PDF tools that run in your browser.'},
    {'@context': 'https://schema.org', '@type': 'Organization', 'name': BRAND, 'url': SITE + '/', 'logo': SITE + '/icon-512.png', 'email': 'support@pdffoto.com', 'contactPoint': {'@type': 'ContactPoint', 'contactType': 'customer support', 'email': 'support@pdffoto.com'}},
    {'@context': 'https://schema.org', '@type': 'WebApplication', 'name': BRAND, 'url': SITE + '/', 'applicationCategory': 'MultimediaApplication',
     'operatingSystem': 'Any (web browser)', 'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'USD'},
     'featureList': ['Passport, visa and ID photo maker for 103 countries', 'HEIC to JPG and image format converter',
                     'AI background remover', 'Image compressor', 'Merge PDF', 'Split PDF', 'Compress PDF', 'PDF to JPG']},
]

page = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{BRAND} – Free Passport Photo Maker, Image Converter &amp; PDF Tools</title>
<meta name="description" content="Make passport, visa and ID photos for 103 countries, convert HEIC to JPG, remove backgrounds, compress images and merge PDFs - free, no sign-up, and your files never leave your device.">
<link rel="canonical" href="{SITE}/">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="manifest" href="manifest.json">
<meta name="theme-color" content="#4f46e5">
<link rel="stylesheet" href="assets/style.css">
<!-- ADSENSE: paste your AdSense <script> here after approval -->
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<style>.pills{{display:flex;flex-wrap:wrap;gap:8px}}.pills a{{background:#fff;border:1px solid var(--line);border-radius:99px;padding:7px 13px;font-size:14px;color:var(--text)}}.pills a:hover{{border-color:var(--brand);color:var(--brand)}}.pills small{{color:var(--muted)}}</style>
</head>
<body>
{NAV}
<main>
  <p class="center"><span class="badge">🔒 100% in your browser · nothing uploaded · free</span></p>
  <h1>Passport photos, image converter &amp; PDF tools — free and private</h1>
  <p class="sub">Official photo sizes for 103 countries, every image format, and the PDF tools you use most. No sign-up, no watermark.</p>
  <div class="recent" id="recent" hidden></div>

  <div class="grid">
    <a class="card" href="id-photo.html" style="border-color:var(--brand)"><div class="ic">🪪</div><h3>Passport &amp; ID Photo</h3><p>103 countries, 276 documents. Official size, background and print sheet set automatically.</p></a>
    <a class="card" href="image-converter.html"><div class="ic">🔄</div><h3>Image Converter</h3><p>HEIC (iPhone), WebP, AVIF, PNG, JPG, TIFF, GIF, BMP, SVG, ICO, PDF.</p></a>
    <a class="card" href="remove-background.html"><div class="ic">✂️</div><h3>Remove Background</h3><p>AI cut-out to transparent PNG or white / blue / red background.</p></a>
    <a class="card" href="remove-objects.html"><div class="ic">🪄</div><h3>Remove Objects</h3><p>Paint over people, wires or spots in your photo — AI erases them.</p></a>
    <a class="card" href="resize-image.html"><div class="ic">📐</div><h3>Resize Image</h3><p>Pixels, cm, inches or a file size like 50 KB.</p></a>
    <a class="card" href="add-watermark-to-photo.html"><div class="ic">©️</div><h3>Watermark Photos</h3><p>Add your name or © to many photos at once.</p></a>
    <a class="card" href="jpg-to-pdf.html"><div class="ic">📄</div><h3>JPG to PDF</h3><p>Photos, scans and iPhone HEIC to one PDF. Reorder, rotate, A4 or Letter.</p></a>
    <a class="card" href="word-to-pdf.html"><div class="ic">📝</div><h3>Word to PDF</h3><p>Convert DOCX to PDF in your browser. Nothing uploaded.</p></a>
    <a class="card" href="compress-image.html"><div class="ic">🗜️</div><h3>Compress Image</h3><p>Shrink JPG, PNG and WebP up to 90%, in bulk.</p></a>
    <a class="card" href="merge-pdf.html"><div class="ic">📎</div><h3>Merge PDF</h3><p>Combine PDFs in any order.</p></a>
    <a class="card" href="pdf-to-jpg.html"><div class="ic">🖼️</div><h3>PDF to JPG</h3><p>Turn every PDF page into a JPG or PNG image.</p></a>
    <a class="card" href="compress-pdf.html"><div class="ic">📉</div><h3>Compress PDF</h3><p>Shrink large PDFs for email and upload forms.</p></a>
    <a class="card" href="split-pdf.html"><div class="ic">✂️</div><h3>Split PDF</h3><p>Split into pages or extract page ranges.</p></a>
    <a class="card" href="sign-pdf.html"><div class="ic">✍️</div><h3>Sign PDF</h3><p>Draw or type your signature and place it on any page.</p></a>
    <a class="card" href="organize-pdf.html"><div class="ic">🗂️</div><h3>Organize PDF</h3><p>Reorder, delete and rotate pages by drag and drop.</p></a>
    <a class="card" href="watermark-pdf.html"><div class="ic">💧</div><h3>Add Watermark</h3><p>Stamp CONFIDENTIAL, DRAFT or your text on every page.</p></a>
    <a class="card" href="add-page-numbers-pdf.html"><div class="ic">🔢</div><h3>Add Page Numbers</h3><p>1, Page 1, Page 1 of 10 — top or bottom.</p></a>
    <a class="card" href="rotate-pdf.html"><div class="ic">🔃</div><h3>Rotate PDF</h3><p>Fix sideways pages and save permanently.</p></a>
    <a class="card" href="pdf-to-text.html"><div class="ic">🔤</div><h3>PDF to Text</h3><p>Extract the text to copy or save as .txt.</p></a>
    <a class="card" href="my-files.html"><div class="ic">🗂️</div><h3>My Files</h3><p>Your recent results, kept only on this device.</p></a>
  </div>

  <h2 style="margin-top:34px">🔥 Popular right now</h2>
  <div class="pills"><a href="compress-pdf-to-100kb.html">Compress PDF to 100 KB</a><a href="compress-pdf-to-200kb.html">Compress PDF to 200 KB</a><a href="compress-pdf-to-1mb.html">Compress PDF to 1 MB</a><a href="compress-image-to-20kb.html">Image to 20 KB</a><a href="compress-image-to-50kb.html">Image to 50 KB</a><a href="compress-image-to-100kb.html">Image to 100 KB</a><a href="2x2-photo-maker.html">2x2 photo</a><a href="passport-size-photo-maker.html">Passport size photo</a><a href="35x45-photo-maker.html">35×45 photo</a><a href="3x4-photo-maker.html">3×4 photo</a><a href="4x6-photo-maker.html">4×6 cm photo</a><a href="passport-photo-background-change.html">Passport photo background change</a><a href="change-background-to-white.html">White background</a><a href="change-background-to-blue.html">Blue background</a><a href="change-background-to-red.html">Red background</a><a href="image-to-pdf.html">Image to PDF</a><a href="png-to-pdf.html">PNG to PDF</a><a href="convert/heic-to-jpg.html">HEIC to JPG</a><a href="convert/webp-to-jpg.html">WebP to JPG</a><a href="convert/png-to-jpg.html">PNG to JPG</a></div>

  <h2 style="margin-top:34px">📝 Exam &amp; job form photo and signature</h2>
  <div class="pills"><a href="ibps-photo-signature-size.html">IBPS photo &amp; signature</a><a href="sbi-photo-signature-size.html">SBI PO &amp; Clerk</a><a href="ssc-photo-signature-size.html">SSC signature 10–20 KB</a><a href="upsc-photo-signature-size.html">UPSC photo &amp; signature</a><a href="neet-photo-signature-size.html">NEET photo size</a><a href="photo-resize-20kb-50kb.html">Photo 20–50 KB</a><a href="signature-resize-10kb-20kb.html">Signature 10–20 KB</a></div>

  <h2 style="margin-top:34px">🧮 Free calculators — install any of them as an app</h2>
  <div class="pills"><a href="calc/percentage-calculator.html">Percentage</a><a href="calc/age-calculator.html">Age</a><a href="calc/days-between-dates.html">Days between dates</a><a href="calc/bmi-calculator.html">BMI</a><a href="calc/loan-calculator.html">Loan &amp; mortgage</a><a href="calc/compound-interest-calculator.html">Compound interest</a><a href="calc/discount-calculator.html">Discount</a><a href="calc/tip-calculator.html">Tip &amp; split bill</a><a href="calc/hours-calculator.html">Work hours</a></div>

  <p class="center" style="margin-top:20px"><button class="btn" data-install hidden>⬇ Install {BRAND} — works offline</button></p>
  <p class="stat" id="stat"></p>

  <section class="content">
    <h2>Popular passport &amp; visa photo sizes</h2>
    <div class="pills">{''.join(popular_docs)}</div>
    <p><a href="passport-photo/">See all 103 countries and 276 documents →</a></p>
    <h2>Popular image conversions</h2>
    <div class="pills">{conv}</div>
  </section>

  <div class="ad-slot"><!-- ADSENSE ad unit --> Ad</div>

  <section class="content">
    <h2>Why {BRAND}?</h2>
    <p><b>Private by design.</b> Most online converters upload your files to a server. {BRAND} does all the work inside your browser, so passports, IDs and contracts never leave your device.</p>
    <p><b>Accurate photo sizes.</b> Each country page lists the official size in millimetres and pixels, the background colour and head height, with a link to the issuing authority.</p>
    <p><b>Free, no sign-up, no watermark.</b> The site is supported by ads.</p>
    <h2>FAQ</h2>
    <h3>How do I make a passport photo at home?</h3><p>Open the <a href="id-photo.html">passport photo maker</a>, pick your country and document, upload a phone photo taken against any wall, then download the digital file or a 4×6" print sheet.</p>
    <h3>How do I convert HEIC to JPG?</h3><p>Open the <a href="convert/heic-to-jpg.html">HEIC to JPG converter</a> and drop your iPhone photos. They're converted in your browser in seconds.</p>
    <h3>Are my files uploaded?</h3><p>No. Every tool runs locally in your web browser.</p>
  </section>
</main>
{FOOT.replace('</footer>', BADGE + '</footer>')}
<script type="module">
import './assets/common.js';
const names = {{'remove-background.html':'✂️ Remove Background','compress-image.html':'🗜️ Compress','merge-pdf.html':'📎 Merge PDF','jpg-to-pdf.html':'📄 JPG to PDF','word-to-pdf.html':'📝 Word to PDF','pdf-to-jpg.html':'🖼️ PDF to JPG','compress-pdf.html':'📉 Compress PDF','split-pdf.html':'✂️ Split PDF','id-photo.html':'🪪 ID Photo','image-converter.html':'🔄 Converter'}};
try {{
  const r = JSON.parse(localStorage.getItem('recent_tools') || '[]').filter(p => names[p]);
  if (r.length) {{ const el = document.getElementById('recent'); el.hidden = false;
    el.innerHTML = '<span style="color:var(--muted);font-size:14px;align-self:center">Continue:</span>' + r.map(p => `<a href="${{p}}">${{names[p]}}</a>`).join(''); }}
  const n = +localStorage.getItem('uses_total') || 0;
  if (n) document.getElementById('stat').textContent = `You've processed ${{n}} file${{n > 1 ? 's' : ''}} privately with {BRAND}.`;
}} catch {{}}
</script>
</body>
</html>
'''
(ROOT / 'index.html').write_text(page)
print('home written')
