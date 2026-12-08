"""about.html and contact.html (needed for trust and for AdSense review)."""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from build_pages import NAV, FOOT, SITE, BRAND  # noqa: E402
ROOT = pathlib.Path(__file__).resolve().parent.parent
EMAIL = 'support@pdffoto.com'

def page(slug, title, desc, h1, body, ld):
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{SITE}/{slug}.html">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="manifest" href="manifest.json">
<meta name="theme-color" content="#4f46e5">
<link rel="stylesheet" href="assets/style.css">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>
<body>
{NAV}
<main>
  <h1>{h1}</h1>
  <section class="content">{body}</section>
</main>
{FOOT}
<script type="module">import './assets/common.js';</script>
</body>
</html>
'''

about = f'''
<p class="answer"><b>{BRAND}</b> is a free set of photo and PDF tools that run entirely in your web browser. Your files are processed on your own device and are never uploaded to our servers.</p>
<h2>What you can do here</h2>
<ul>
<li><a href="id-photo.html">Passport &amp; ID photos</a> with the official size and background for 103 countries (276 documents), plus printable 4×6 sheets.</li>
<li><a href="remove-background.html">Remove backgrounds</a>, <a href="remove-objects.html">erase unwanted objects</a>, <a href="compress-image.html">compress</a>, <a href="resize-image.html">resize</a>, <a href="add-watermark-to-photo.html">watermark</a> and <a href="image-converter.html">convert</a> images (HEIC, WebP, PNG, JPG and more).</li>
<li>PDF tools: <a href="jpg-to-pdf.html">JPG to PDF</a>, <a href="word-to-pdf.html">Word to PDF</a>, <a href="merge-pdf.html">merge</a>, <a href="compress-pdf.html">compress</a>, <a href="split-pdf.html">split</a>, <a href="sign-pdf.html">sign</a>, <a href="organize-pdf.html">organize</a>, <a href="watermark-pdf.html">watermark</a> and more.</li>
<li><a href="calc/">Everyday calculators</a> you can install as apps.</li>
</ul>
<h2>Why we built it</h2>
<p>Most online converters make you upload personal documents — passports, contracts, bank statements — to someone else’s server. We think that should not be necessary. Modern browsers are powerful enough to do this work locally, so {BRAND} does exactly that: faster, private by design, and free.</p>
<h2>How we keep it free</h2>
<p>{BRAND} is supported by advertising. Ads never see your files, because your files never leave your device. See our <a href="privacy.html">Privacy Policy</a> for details.</p>
<h2>Accuracy</h2>
<p>Photo sizes follow official government requirements, and each document page links to its official source. Rules change, so please check your application’s instructions before submitting. Found an error? <a href="contact.html">Tell us</a> and we will fix it.</p>
<h2>Open-source credits</h2>
<p>{BRAND} is built with open-source software including pdf.js, pdf-lib, ONNX Runtime Web, MI-GAN, @imgly/background-removal, docx-preview and passport-photo-specs. Our source code is public on <a href="https://github.com/tsoonsiangiqi/localtools" rel="noopener">GitHub</a>.</p>
<h2>Contact</h2>
<p>Email <a href="mailto:{EMAIL}">{EMAIL}</a> — see <a href="contact.html">Contact</a>.</p>
'''
contact = f'''
<p class="answer">Questions, bug reports, wrong photo sizes, feature ideas or copyright notices: email <a href="mailto:{EMAIL}"><b>{EMAIL}</b></a>. We usually reply within 2 business days.</p>
<h2>Before you write</h2>
<ul>
<li><b>Please do not send us your photos or documents.</b> Our tools work on your device, so we never need your files to help you.</li>
<li>For a wrong passport or visa photo size, tell us the country, the document and the official page that shows the correct size.</li>
<li>For a bug, tell us the tool, your browser (Chrome, Safari, Edge…) and what happened.</li>
</ul>
<h2>Copyright and takedown requests</h2>
<p>If you believe content on {BRAND} infringes your rights, email <a href="mailto:{EMAIL}">{EMAIL}</a> with the page address and the details of your claim. See our <a href="terms.html">Terms &amp; Copyright</a> · <a href="about.html">About</a> · <a href="contact.html">Contact</a> page.</p>
<h2>Privacy</h2>
<p>How we handle data is described in our <a href="privacy.html">Privacy Policy</a>.</p>
'''
(ROOT / 'about.html').write_text(page('about', f'About {BRAND} – Free, Private Photo & PDF Tools', f'{BRAND} is a free set of passport photo, image and PDF tools that run in your browser. Your files are never uploaded.', f'About {BRAND}', about,
    {'@context': 'https://schema.org', '@type': 'AboutPage', 'name': f'About {BRAND}', 'url': f'{SITE}/about.html', 'publisher': {'@type': 'Organization', 'name': BRAND, 'url': SITE, 'email': EMAIL}}))
(ROOT / 'contact.html').write_text(page('contact', f'Contact {BRAND} – Support, Feedback & Copyright', f'Contact {BRAND} support at {EMAIL} for help, bug reports, photo size corrections and copyright notices.', f'Contact {BRAND}', contact,
    {'@context': 'https://schema.org', '@type': 'ContactPage', 'name': f'Contact {BRAND}', 'url': f'{SITE}/contact.html', 'mainEntity': {'@type': 'Organization', 'name': BRAND, 'url': SITE, 'email': EMAIL, 'contactPoint': {'@type': 'ContactPoint', 'contactType': 'customer support', 'email': EMAIL}}}))
print('about + contact written')
