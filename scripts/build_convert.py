"""Generate image-converter.html and convert/<from>-to-<to>.html landing pages. Run after build_pages.py."""
import json, pathlib, html, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from build_pages import NAV, FOOT, SITE, BRAND  # noqa: E402  (re-runs build_pages, which is fine)

ROOT = pathlib.Path(__file__).resolve().parent.parent
e = html.escape
NAMES = {'heic': 'HEIC', 'jpg': 'JPG', 'png': 'PNG', 'webp': 'WebP', 'avif': 'AVIF', 'gif': 'GIF', 'bmp': 'BMP',
         'tiff': 'TIFF', 'svg': 'SVG', 'ico': 'ICO', 'pdf': 'PDF'}
NOTES = {
    'heic': 'HEIC is the default photo format on iPhone and iPad. Many Windows apps, websites and printers can\'t open it, so converting to JPG is the easiest fix.',
    'webp': 'WebP is Google\'s web image format. It\'s small, but some editors and upload forms still don\'t accept it.',
    'avif': 'AVIF is a newer, very efficient format. Older software often can\'t open it.',
    'png': 'PNG is lossless and supports transparency, which makes it great for screenshots and logos, though files can be large.',
    'jpg': 'JPG is the most compatible photo format: it opens everywhere and keeps file sizes small.',
    'tiff': 'TIFF is used by scanners and print shops. Files are large and browsers can\'t display them.',
    'bmp': 'BMP is an old uncompressed Windows format with very large files.',
    'gif': 'GIF supports simple animation and transparency but only 256 colours.',
    'svg': 'SVG is a vector format. Converting to PNG or JPG creates a normal picture you can share anywhere.',
    'ico': 'ICO is the icon format used for website favicons and Windows icons.',
}
PAIRS = [('heic', 'jpg'), ('heic', 'png'), ('heic', 'webp'), ('heic', 'pdf'), ('webp', 'jpg'), ('webp', 'png'), ('png', 'jpg'),
         ('jpg', 'png'), ('avif', 'jpg'), ('avif', 'png'), ('png', 'webp'), ('jpg', 'webp'), ('tiff', 'jpg'), ('tiff', 'png'),
         ('bmp', 'jpg'), ('bmp', 'png'), ('gif', 'png'), ('gif', 'jpg'), ('svg', 'png'), ('svg', 'jpg'), ('png', 'ico'),
         ('jpg', 'ico'), ('png', 'gif'), ('jpg', 'gif'), ('png', 'bmp'), ('jpg', 'tiff'), ('png', 'tiff'), ('png', 'avif'), ('jpg', 'avif')]

TOOL = '''
  <div class="panel row" style="justify-content:center">
    <label class="opt">Convert to <select id="to" style="font-size:16px;padding:6px 10px;border-radius:8px"></select></label>
    <label class="opt" id="qwrap">Quality <b id="qv">90</b>% <input type="range" id="q" min="40" max="100" value="90"></label>
    <label class="opt" id="bgwrap">Transparent areas become <input type="color" id="bg" value="#ffffff"></label>
    <label class="opt">Max width
      <select id="maxw"><option value="0">Original</option><option value="3840">3840 px</option><option value="1920">1920 px</option><option value="1280">1280 px</option><option value="800">800 px</option></select></label>
  </div>
  <div class="drop" id="drop" style="margin-top:16px">
    <strong>Drop images here, click to choose, or paste</strong>
    <span style="color:var(--muted)">HEIC · HEIF · JPG · PNG · WebP · AVIF · GIF · BMP · TIFF · SVG · ICO — batch supported</span>
  </div>
  <input type="file" id="file" accept="image/*,.heic,.heif,.hif,.tif,.tiff,.svg,.ico,.bmp,.avif" multiple hidden>
  <div class="panel" id="work" hidden>
    <div class="row" style="justify-content:space-between"><div id="summary"></div><button class="btn" id="all">Download all</button></div>
    <ul class="filelist" id="list" style="margin-top:14px"></ul>
  </div>
  <div class="ad-slot"><!-- ADSENSE ad unit --> Ad</div>'''


def page(path, title, desc, h1, sub, content, preset, faq):
    base = '../' * path.count('/')
    ld = {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faq]}
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
{f'<base href="{base}">' if base else ''}
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{SITE}/{path}">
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
  <p class="center"><span class="badge">🔒 Converted on your device · nothing uploaded</span></p>
  <h1>{e(h1)}</h1>
  <p class="sub">{sub}</p>
{TOOL}
{content}
</main>
{FOOT}
<script type="module">
import {{ initConverter }} from './assets/convert.js';
initConverter({json.dumps(preset)});
</script>
</body>
</html>
'''


links = ' · '.join(f'<a href="convert/{a}-to-{b}.html">{NAMES[a]} to {NAMES[b]}</a>' for a, b in PAIRS)
COMMON_FAQ = [('Are my images uploaded?', 'No. Conversion happens inside your browser, so your photos stay on your device.'),
              ('Does converting remove location data?', 'Yes. The converted file is re-encoded without the original EXIF metadata such as GPS location.')]
out = []
main_content = f'''<section class="content">
  <h2>Supported formats</h2>
  <p><b>Open:</b> HEIC/HEIF (iPhone), JPG, PNG, WebP, AVIF, GIF (first frame), BMP, TIFF, SVG, ICO.<br>
  <b>Save as:</b> JPG, PNG, WebP, AVIF (Chrome/Edge/Firefox), GIF, BMP, TIFF, ICO (favicon, 16–256 px), PDF.</p>
  <h2>Popular conversions</h2><p>{links}</p>
  <h2>FAQ</h2>
  <h3>How do I convert iPhone photos (HEIC) to JPG?</h3><p>Choose JPG above and drop your .heic files. They're converted on your device in seconds.</p>
  <h3>Is there a file limit?</h3><p>No limits and no sign-up. Very large files depend on your device's memory.</p>
  <h3>Are my images uploaded?</h3><p>No. Everything runs in your browser.</p>
  <p style="color:var(--muted);font-size:13px">HEIC decoding uses <a href="https://github.com/hoppergee/heic-to">heic-to</a> (libheif, LGPL-3.0); TIFF uses <a href="https://github.com/photopea/UTIF.js">UTIF.js</a> (MIT).</p>
</section>'''
out.append(('image-converter.html', page('image-converter.html', f'Image Converter – Convert HEIC, WebP, PNG to JPG & More, Free Online | {BRAND}',
    'Convert images between HEIC, JPG, PNG, WebP, AVIF, GIF, BMP, TIFF, SVG, ICO and PDF for free. Batch convert in your browser - no upload, no sign-up.',
    'Image Converter', 'Convert any photo format — including iPhone HEIC — in bulk. Free, private, instant.', main_content, {},
    [('What image formats can I convert?', 'HEIC, HEIF, JPG, PNG, WebP, AVIF, GIF, BMP, TIFF, SVG and ICO to JPG, PNG, WebP, AVIF, GIF, BMP, TIFF, ICO or PDF.')] + COMMON_FAQ)))

for a, b in PAIRS:
    A, B = NAMES[a], NAMES[b]
    others = ' · '.join(f'<a href="convert/{x}-to-{y}.html">{NAMES[x]} to {NAMES[y]}</a>' for x, y in PAIRS if (x == a or y == b) and (x, y) != (a, b))
    content = f'''<section class="content">
  <h2>How to convert {A} to {B}</h2>
  <ol><li>Drop your {A} files into the box above (or click to choose). You can add many at once.</li>
  <li>{B} is already selected. {"Adjust quality if you want smaller files." if b in ("jpg", "webp", "avif") else ""}</li>
  <li>Click <b>Download</b> or <b>Download all</b>.</li></ol>
  <h2>About {A} and {B}</h2>
  <p>{e(NOTES.get(a, ''))} {e(NOTES.get(b, ''))}</p>
  <h2>FAQ</h2>
  <h3>Is this {A} to {B} converter free?</h3><p>Yes, with no sign-up, no watermark and no file limit.</p>
  <h3>Are my files uploaded?</h3><p>No. Conversion happens in your browser.</p>
  <h2>Related converters</h2><p>{others}</p>
  <p><a href="image-converter.html">← All formats</a></p>
</section>'''
    path = f'convert/{a}-to-{b}.html'
    out.append((path, page(path, f'{A} to {B} Converter – Free, Batch, No Upload | {BRAND}',
        f'Convert {A} to {B} online for free. Batch convert in your browser in seconds - no upload, no sign-up, no watermark.',
        f'{A} to {B} Converter', f'Convert {A} images to {B} in bulk — free and private.', content, {'to': b},
        [(f'How do I convert {A} to {B}?', f'Drop your {A} files on this page; they are converted to {B} in your browser and you can download them immediately.')] + COMMON_FAQ)))

(ROOT / 'convert').mkdir(exist_ok=True)
for p, s in out:
    (ROOT / p).write_text(s)

sm = (ROOT / 'sitemap.xml').read_text()
import datetime
today = datetime.date.today().isoformat()
add = ''.join(f'  <url><loc>{SITE}/{p}</loc><lastmod>{today}</lastmod></url>\n' for p, _ in out if f'{SITE}/{p}<' not in sm)
(ROOT / 'sitemap.xml').write_text(sm.replace('</urlset>', add + '</urlset>'))
llms = (ROOT / 'llms.txt').read_text()
if 'Image converter' not in llms:
    llms += f'- [Image converter (HEIC, WebP, AVIF, PNG, JPG, TIFF, GIF, BMP, SVG, ICO, PDF)]({SITE}/image-converter.html)\n'
    llms += ''.join(f'- [{NAMES[a]} to {NAMES[b]}]({SITE}/convert/{a}-to-{b}.html)\n' for a, b in PAIRS[:8])
    (ROOT / 'llms.txt').write_text(llms)
print(len(out), 'converter pages')
