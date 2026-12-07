"""Generate pdf-to-jpg.html, split-pdf.html, compress-pdf.html (+ keyword alias pages). Run after build_pages.py."""
import json, pathlib, html, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from build_pages import NAV, FOOT, SITE, BRAND  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
e = html.escape

TOOLS = {
 'pdf-to-jpg': dict(
   title='PDF to JPG Converter – Free, High Quality, No Upload | PDFfoto',
   desc='Convert PDF to JPG or PNG images online for free. Every page becomes a high-quality image, downloaded as a ZIP. Runs in your browser - no upload, no sign-up, no watermark.',
   h1='PDF to JPG', sub='Turn every PDF page into a high-quality JPG or PNG image. Free and private.', badge='🔒 Converted on your device · nothing uploaded',
   opts='''<label class="opt">Format <select id="fmt"><option value="jpg">JPG</option><option value="png">PNG</option></select></label>
    <label class="opt">Quality <select id="dpi"><option value="96">Standard (96 DPI)</option><option value="150" selected>High (150 DPI)</option><option value="300">Print (300 DPI)</option></select></label>''',
   steps=['Drop your PDF into the box above.', 'Choose JPG or PNG and the image quality (150 DPI suits most uses; 300 DPI for printing).', 'Download each page, or all pages at once as a ZIP.'],
   faq=[('How do I convert a PDF to JPG?', 'Drop the PDF on this page, choose JPG and quality, then download the images. Each page becomes one image.'),
        ('Is it free and private?', 'Yes. The conversion runs inside your browser, so your PDF is never uploaded, and there is no sign-up or watermark.'),
        ('Can I convert PDF to PNG?', 'Yes, choose PNG as the format. PNG is lossless and best for text and diagrams.'),
        ('Does it work with scanned PDFs?', 'Yes. Scanned pages are rendered as images just like any other page.')],
   kind='pdf2img', key='pdf to jpg'),
 'split-pdf': dict(
   title='Split PDF – Free Online PDF Splitter, Extract Pages, No Upload | PDFfoto',
   desc='Split a PDF into single pages or custom page ranges for free. Extract the pages you need in your browser - no upload, no sign-up, no watermark.',
   h1='Split PDF', sub='Split a PDF into separate pages or extract page ranges. Free, fast and private.', badge='🔒 Split on your device · nothing uploaded',
   opts='''<label class="opt">Split <select id="mode" onchange="document.getElementById('rwrap').hidden=this.value==='all'"><option value="all">Every page into its own PDF</option><option value="ranges">Custom ranges</option></select></label>
    <label class="opt" id="rwrap" hidden>Ranges <input id="ranges" placeholder="e.g. 1-3, 5, 8-10" style="font-size:15px;padding:7px 10px;border:1px solid var(--line);border-radius:8px;width:180px"></label>''',
   steps=['Drop your PDF into the box above.', 'Choose “Every page” or type ranges like 1-3, 5, 8-10 (each range becomes one PDF).', 'Download the files, or all of them as a ZIP.'],
   faq=[('How do I split a PDF into separate pages?', 'Choose “Every page into its own PDF”, drop your file and download the ZIP.'),
        ('How do I extract specific pages from a PDF?', 'Choose “Custom ranges” and type the pages, e.g. 2-4 or 1, 3, 7. Each range is saved as a separate PDF.'),
        ('Is my PDF uploaded?', 'No. Splitting happens in your browser.'), ('Can I split a password-protected PDF?', 'Remove the password first; encrypted PDFs cannot be split.')],
   kind='split', key='split pdf'),
 'compress-pdf': dict(
   title='Compress PDF – Reduce PDF File Size Online Free, No Upload | PDFfoto',
   desc='Compress PDF files online for free and make them small enough for email and upload forms. Three compression levels. Runs in your browser - no upload, no watermark.',
   h1='Compress PDF', sub='Shrink large PDFs for email and online forms. Choose how strong the compression should be.', badge='🔒 Compressed on your device · nothing uploaded',
   opts='''<label class="opt">Compression <select id="level"><option value="150:0.75">Recommended (good quality)</option><option value="110:0.6" selected>Strong (smaller file)</option><option value="72:0.45">Extreme (smallest file)</option></select></label>''',
   steps=['Drop your PDF into the box above.', 'Pick a compression level. Strong works for most email and upload limits.', 'Download the smaller PDF.'],
   faq=[('How do I reduce the size of a PDF?', 'Drop the PDF on this page, choose a compression level and download the result.'),
        ('Will the text still be selectable?', 'No. To get large savings, each page is turned into an optimized image, so text cannot be selected or searched afterwards. Keep your original if you need editable text.'),
        ('Is my PDF uploaded?', 'No. Compression runs in your browser, so contracts and IDs stay on your device.'),
        ('What if the file gets bigger?', 'Some PDFs are already optimized. In that case we keep your original and suggest a stronger level.')],
   kind='compress', key='compress pdf'),
 'word-to-pdf': dict(
   title='Word to PDF Converter – Free DOCX to PDF Online, No Upload | PDFfoto',
   desc='Convert Word documents (DOCX) to PDF online for free. Pages, images, tables, headers and footers are kept. Runs in your browser - no upload, no sign-up, no watermark.',
   h1='Word to PDF', sub='Convert a Word document (.docx) to PDF in seconds. Free, private, no sign-up.', badge='🔒 Converted on your device · nothing uploaded',
   drop='Drop a Word file (.docx) here or click to choose', dropsub='DOCX from Word, Google Docs, WPS or LibreOffice',
   accept='.docx,application/vnd.openxmlformats-officedocument.wordprocessingml.document,.doc,application/msword',
   opts='',
   extra='''<div id="printbox" class="center" hidden style="margin-top:12px"><button class="btn small" id="print" type="button">🖨 Need selectable text? Print → Save as PDF</button>
      <p class="hint">Opens your browser's print window. Choose “Save as PDF” as the printer to get a PDF with selectable, searchable text.</p></div>
    <div class="preview-pages" id="preview"></div>''',
   steps=['Drop your .docx file into the box above.', 'Wait a few seconds while each page is rendered, then the PDF downloads automatically.', 'Check the preview. If you need selectable text, use “Print → Save as PDF”.'],
   faq=[('How do I convert Word to PDF for free?', 'Drop your .docx file on this page. The PDF is created in your browser and downloads automatically, with no sign-up or watermark.'),
        ('Is my document uploaded?', 'No. The conversion runs on your device, so contracts, CVs and other private documents never leave your computer or phone.'),
        ('Will the layout stay the same?', 'Text, images, tables, headers, footers and page breaks are kept. Very complex layouts (text boxes, SmartArt, unusual fonts) may look slightly different, so check the preview before sending.'),
        ('Can I convert an old .doc file?', 'Not directly. Open it in Word, Google Docs or LibreOffice, save it as .docx, then convert it here.'),
        ('Can I select or copy text in the PDF?', 'The standard download keeps the exact look of every page as an image. If you need selectable, searchable text, click “Print → Save as PDF” after converting.')],
   kind='word2pdf', key='convert Word to PDF'),
}


def page(slug, T):
    steps = ''.join(f'<li>{s}</li>' for s in T['steps'])
    faq = ''.join(f'<h3>{q}</h3><p>{a}</p>' for q, a in T['faq'])
    ld = [{'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in T['faq']]},
          {'@context': 'https://schema.org', '@type': 'WebApplication', 'name': f'{BRAND} {T["h1"]}', 'url': f'{SITE}/{slug}.html',
           'applicationCategory': 'BusinessApplication', 'operatingSystem': 'Any (web browser)', 'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'USD'}}]
    others = ' · '.join(f'<a href="{s}.html">{TOOLS[s]["h1"]}</a>' for s in TOOLS if s != slug) + ' · <a href="merge-pdf.html">Merge PDF</a> · <a href="jpg-to-pdf.html">JPG to PDF</a>'
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(T['title'])}</title>
<meta name="description" content="{e(T['desc'])}">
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
  <div class="drop" id="drop">
    <strong>{T.get('drop', 'Drop a PDF here or click to choose')}</strong>
    <span style="color:var(--muted)">{T.get('dropsub', 'Works offline after the first visit')}</span>
  </div>
  <input type="file" id="file" accept="{T.get('accept', 'application/pdf,.pdf')}" hidden>
  {f'<div class="panel row" style="justify-content:center;margin-top:16px">{T["opts"]}</div>' if T['opts'] else ''}
  <div class="panel" id="work" hidden>
    <div class="status" id="status"></div>
    <div class="bar"><i id="bar"></i></div>
    <ul class="filelist" id="list" style="margin-top:14px"></ul>
    {T.get('extra', '')}
  </div>
  <div class="ad-slot"><!-- ADSENSE ad unit --> Ad</div>
  <section class="content">
    <h2>How to {T['key']} online</h2>
    <ol>{steps}</ol>
    <h2>FAQ</h2>{faq}
    <h2>More PDF tools</h2><p>{others}</p>
  </section>
</main>
{FOOT}
<script type="module">
import {{ initPdfTool }} from './assets/pdftools.js';
initPdfTool({json.dumps(T['kind'])});
</script>
</body>
</html>
'''


for slug, T in TOOLS.items():
    (ROOT / f'{slug}.html').write_text(page(slug, T))
print('pdf tool pages:', len(TOOLS))
