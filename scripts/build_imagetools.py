"""resize-image.html and add-watermark-to-photo.html. Run after build_pages.py."""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from build_pages import NAV, FOOT, SITE, BRAND  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
INP = 'style="font-size:15px;padding:7px 10px;border:1px solid var(--line);border-radius:8px;width:90px"'
FMT = '<label class="opt">Format <select id="fmt"><option value="keep">Same as original</option><option value="image/jpeg">JPG</option><option value="image/png">PNG</option><option value="image/webp">WebP</option></select></label>'

PAGES = {
 'resize-image': dict(
  title='Resize Image Online Free – Change Photo Size in Pixels, cm or KB | PDFfoto',
  desc='Resize images online for free: set width and height in pixels, cm, inches or percent, or shrink a photo to a file size like 50 KB. Batch resize JPG, PNG, WebP, HEIC. No upload.',
  h1='Resize Image', sub='Change the size of photos in pixels, centimetres, inches or percent — or to a file size like 50 KB. Free, batch, private.',
  badge='🔒 Resized on your device · nothing uploaded',
  opts=f'''<label class="opt">Resize by <select id="unit"><option value="px">Pixels</option><option value="pct">Percent</option><option value="cm">Centimetres</option><option value="in">Inches</option></select></label>
    <span id="sizewrap" class="row" style="gap:8px"><label class="opt">Width <input id="w" type="number" min="1" step="any" {INP}></label><label class="opt">Height <input id="h" type="number" min="1" step="any" {INP}></label>
    <label class="opt"><input type="checkbox" id="lock" checked> Keep proportions</label></span>
    <label class="opt" id="pctwrap" hidden>Scale <input id="pct" type="number" value="50" min="1" max="1000" {INP}> %</label>
    <label class="opt" id="dpiwrap" hidden>DPI <input id="dpi" type="number" value="300" min="72" max="1200" {INP}></label>
    {FMT}
    <label class="opt">Max file size <select id="target"><option value="0">No limit</option><option value="20480">20 KB</option><option value="51200">50 KB</option><option value="102400">100 KB</option><option value="204800">200 KB</option><option value="512000">500 KB</option><option value="1048576">1 MB</option></select></label>''',
  extra='',
  steps=['Choose how to resize: pixels, percent, centimetres or inches.', 'Type the new width or height (the other side follows automatically), or pick a maximum file size.', 'Drop your photos — the resized copies download right away.'],
  faq=[('How do I resize an image without losing quality?', 'Make it smaller rather than bigger, keep proportions on, and choose PNG or high-quality JPG. Enlarging a small photo always adds blur.'),
       ('How do I resize a photo to 50 KB or 100 KB?', 'Pick the size in “Max file size”. The tool lowers quality step by step, and the pixel size only if needed, until the photo fits — useful for exam and job application forms.'),
       ('How do I resize a photo in cm for printing?', 'Choose “Centimetres”, type the size (for example 3.5 × 4.5) and keep DPI at 300 for sharp prints.'),
       ('Can I resize many images at once?', 'Yes. Drop several photos; each is resized with the same settings and you can download them all as a ZIP.'),
       ('Are my photos uploaded?', 'No. Resizing happens in your browser.')],
  init='initResize', key='resize an image'),
 'add-watermark-to-photo': dict(
  title='Add Watermark to Photo Online Free – Watermark Maker, Batch, No Upload | PDFfoto',
  desc='Add a text watermark to photos online for free. Tile, centre or corner, any colour and transparency, any language. Batch watermark JPG, PNG, WebP and HEIC — nothing uploaded.',
  h1='Add Watermark to Photo', sub='Protect your pictures with your name, brand or ©. Batch watermark in seconds — free and private.',
  badge='🔒 Watermarked on your device · nothing uploaded',
  opts=f'''<label class="opt">Text <input id="wtext" value="© Your Name" style="font-size:15px;padding:7px 10px;border:1px solid var(--line);border-radius:8px;width:170px"></label>
    <label class="opt">Colour <input id="wcolor" type="color" value="#ffffff"></label>
    <label class="opt">Size <select id="wsize"><option value="0.04">Small</option><option value="0.07" selected>Medium</option><option value="0.11">Large</option></select></label>
    <label class="opt">Transparency <select id="wop"><option value="0.25">Light</option><option value="0.45" selected>Medium</option><option value="0.75">Strong</option></select></label>
    <label class="opt">Position <select id="wpos"><option value="tile">Repeat across photo</option><option value="center">Centre</option><option value="bottom-right">Bottom right</option><option value="bottom-left">Bottom left</option><option value="top-right">Top right</option></select></label>
    {FMT}''',
  extra='<canvas id="preview" class="wm-preview"></canvas><p class="center"><button class="btn" id="apply" type="button">Apply &amp; download</button></p>',
  steps=['Drop one or more photos.', 'Type your watermark and choose colour, size, transparency and position — the preview updates live.', 'Click “Apply & download”. Several photos download as a ZIP.'],
  faq=[('How do I add a watermark to a photo for free?', 'Drop the photo, type your text, adjust the style and click “Apply & download”. No sign-up and no extra watermark from us.'),
       ('Can I watermark many photos at once?', 'Yes. Drop a whole set; the same watermark is added to each and you get a ZIP.'),
       ('Which watermark is hardest to remove?', '“Repeat across photo” covers the whole picture, so it is much harder to crop or erase than a corner mark.'),
       ('Does it support Chinese, Arabic or Thai text?', 'Yes, any language your device can display.'),
       ('Can I add a watermark to a PDF instead?', 'Yes — use Add Watermark to PDF.')],
  init='initWatermark', key='add a watermark to a photo'),
}


def page(slug, T):
    ld = [{'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in T['faq']]},
          {'@context': 'https://schema.org', '@type': 'WebApplication', 'name': f'{BRAND} {T["h1"]}', 'url': f'{SITE}/{slug}.html', 'applicationCategory': 'MultimediaApplication',
           'operatingSystem': 'Any (web browser)', 'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'USD'}}]
    steps = ''.join(f'<li>{s}</li>' for s in T['steps'])
    faq = ''.join(f'<h3>{q}</h3><p>{a}</p>' for q, a in T['faq'])
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{T['title']}</title>
<meta name="description" content="{T['desc']}">
<link rel="canonical" href="{SITE}/{slug}.html">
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
  <p class="center"><span class="badge">{T['badge']}</span></p>
  <h1>{T['h1']}</h1>
  <p class="sub">{T['sub']}</p>
  <div class="panel row" style="justify-content:center;margin-bottom:16px">{T['opts']}</div>
  <div class="drop" id="drop">
    <strong>Drop images here, click to choose, or paste</strong>
    <span style="color:var(--muted)">JPG, PNG, WebP, HEIC · many at once</span>
  </div>
  <input type="file" id="file" accept="image/*,.heic,.heif" multiple hidden>
  <div class="panel" id="work" hidden>
    <div class="status" id="status"></div>
    {T['extra']}
    <ul class="filelist" id="list" style="margin-top:14px"></ul>
  </div>
  <div class="ad-slot"><!-- ADSENSE ad unit --> Ad</div>
  <section class="content">
    <h2>How to {T['key']} online</h2>
    <ol>{steps}</ol>
    <h2>FAQ</h2>{faq}
    <h2>More photo tools</h2><p><a href="compress-image.html">Compress Image</a> · <a href="resize-image.html">Resize Image</a> · <a href="add-watermark-to-photo.html">Add Watermark to Photo</a> · <a href="remove-background.html">Remove Background</a> · <a href="remove-objects.html">Remove Objects</a> · <a href="image-converter.html">Image Converter</a> · <a href="id-photo.html">Passport Photo</a></p>
  </section>
</main>
{FOOT}
<script type="module">
import {{ {T['init']} }} from './assets/imgtools.js';
{T['init']}();
</script>
</body>
</html>
'''


for slug, T in PAGES.items():
    (ROOT / f'{slug}.html').write_text(page(slug, T))
print('image tool pages:', len(PAGES))
