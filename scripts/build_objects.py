"""remove-objects.html: paint over unwanted objects in your own photo and AI fills the area in. Run after build_pages.py."""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from build_pages import NAV, FOOT, SITE  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
FAQ = [
    ('How do I remove an object from a photo?', 'Drop your photo, paint over the object with the brush and click Remove. The AI fills the area with matching background. Repeat for more objects.'),
    ('What can I remove?', 'People or tourists in the background, power lines, rubbish, date stamps, spots and small blemishes, stray hairs and other distractions in your own photos.'),
    ('Is my photo uploaded?', 'No. The AI runs inside your browser, so your photo stays on your device. The model (about 30 MB) is downloaded once and then works offline.'),
    ('Can I use this to remove watermarks or logos from other people’s images?', 'No. Watermarks protect the owner’s copyright. Please only edit photos you took yourself or have the right to change.'),
    ('Why does a large area look blurry?', 'The AI works best on small and medium objects. For big areas, remove the object in a few smaller strokes.'),
]
ld = [{'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in FAQ]},
      {'@context': 'https://schema.org', '@type': 'WebApplication', 'name': 'PDFfoto Remove Objects from Photo', 'url': f'{SITE}/remove-objects.html',
       'applicationCategory': 'MultimediaApplication', 'operatingSystem': 'Any (web browser)', 'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'USD'}}]
faq = ''.join(f'<h3>{q}</h3><p>{a}</p>' for q, a in FAQ)

html = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Remove Objects from Photo – Free AI Eraser, No Upload | PDFfoto</title>
<meta name="description" content="Remove unwanted objects, people, power lines and blemishes from your photos with a free AI eraser. Paint over it and it disappears. Runs in your browser - no upload, no sign-up.">
<link rel="canonical" href="{SITE}/remove-objects.html">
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
  <p class="center"><span class="badge">🔒 AI runs on your device · photo never uploaded</span></p>
  <h1>Remove Objects from Photo</h1>
  <p class="sub">Paint over people, power lines, spots or clutter — AI fills the area in as if it was never there.</p>

  <div class="drop" id="drop">
    <strong>Drop a photo here, click to choose, or paste</strong>
    <span style="color:var(--muted)">JPG, PNG, WebP · only edit photos you own or may change</span>
  </div>
  <input type="file" id="file" accept="image/*" hidden>

  <div class="panel" id="editor" hidden>
    <div class="row" style="justify-content:center;gap:12px">
      <div class="sizer"><span>Dot size</span><button type="button" id="smaller" title="Smaller ( [ )">−</button><input type="range" id="brush" min="6" max="120" value="36" aria-label="Dot size"><button type="button" id="bigger" title="Bigger ( ] )">+</button><span class="dot-preview"><i id="dotprev"></i></span><b id="dotnum" class="dot-num"></b></div>
      <button class="btn" id="remove" type="button">✨ Remove</button>
      <button class="btn small ghost" id="clearmask" type="button">Clear brush</button>
      <button class="btn small ghost" id="undo" type="button">↶ Undo</button>
      <button class="btn small ghost" id="save" type="button">⬇ Download</button>
      <button class="btn small ghost" id="another" type="button">New photo</button>
    </div>
    <p id="hint" class="paint-hint"><i></i>Click or drag the red dot over what you want to remove</p>
    <div class="status" id="status" style="text-align:center"></div>
    <div class="paint-wrap"><canvas id="view"></canvas><div id="dot" class="brush-dot" hidden></div></div>
  </div>

  <div class="ad-slot"><!-- ADSENSE ad unit --> Ad</div>

  <section class="content">
    <h2>How to remove unwanted objects from a photo</h2>
    <ol><li>Drop your photo into the box.</li><li>Paint over the object you want to remove.</li><li>Click <b>Remove</b>, repeat if needed, then download.</li></ol>
    <h2>FAQ</h2>{faq}
    <h2>More photo tools</h2><p><a href="remove-background.html">Remove Background</a> · <a href="id-photo.html">Passport &amp; ID Photo</a> · <a href="compress-image.html">Compress Image</a> · <a href="image-converter.html">Image Converter</a> · <a href="watermark-pdf.html">Add Watermark to PDF</a></p>
    <p class="hint">AI model: MI-GAN by Picsart AI Research (MIT License), run with ONNX Runtime Web (MIT).</p>
  </section>
</main>
{FOOT}
<script type="module">
import {{ initObjects }} from './assets/objects.js';
initObjects();
</script>
</body>
</html>
'''
(ROOT / 'remove-objects.html').write_text(html)
print('remove-objects.html written')
