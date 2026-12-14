"""Generate pdf-to-jpg.html, split-pdf.html, compress-pdf.html (+ keyword alias pages). Run after build_pages.py."""
import json, pathlib, html, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from build_pages import NAV, FOOT, SITE, BRAND  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
e = html.escape


WHICH = '''<label class="opt">Pages <select id="which"><option value="all">All pages</option><option value="odd">Odd pages</option><option value="even">Even pages</option><option value="custom">Choose pages…</option></select></label>
    <label class="opt" id="cwrap" hidden>Page numbers <input id="custom" placeholder="e.g. 1, 3-5" style="font-size:15px;padding:7px 10px;border:1px solid var(--line);border-radius:8px;width:140px"></label>'''
ANGLE = '<label class="opt">Rotate <select id="angle"><option value="90">90° right ↻</option><option value="270">90° left ↺</option><option value="180">180°</option></select></label>'
NUMOPTS = ('<label class="opt">Position <select id="pos"><option value="bottom-center">Bottom centre</option><option value="bottom-right">Bottom right</option><option value="bottom-left">Bottom left</option><option value="top-center">Top centre</option><option value="top-right">Top right</option><option value="top-left">Top left</option></select></label>'
           '<label class="opt">Format <select id="fmt"><option value="{n}">1</option><option value="Page {n}">Page 1</option><option value="Page {n} of {t}">Page 1 of 10</option><option value="{n} / {t}">1 / 10</option></select></label>'
           '<label class="opt">Start at <input id="start" type="number" value="1" min="0" style="font-size:15px;padding:7px;border:1px solid var(--line);border-radius:8px;width:70px"></label>'
           '<label class="opt">Size <select id="fsize"><option value="9">Small</option><option value="11" selected>Medium</option><option value="14">Large</option></select></label>')
WMOPTS = ('<label class="opt">Text <input id="wtext" value="CONFIDENTIAL" style="font-size:15px;padding:7px 10px;border:1px solid var(--line);border-radius:8px;width:180px"></label>'
          '<label class="opt">Colour <input id="wcolor" type="color" value="#d92d20"></label>'
          '<label class="opt">Size <select id="wsize"><option value="0.35">Small</option><option value="0.6" selected>Medium</option><option value="0.85">Large</option></select></label>'
          '<label class="opt">Transparency <select id="wop"><option value="0.15">Light</option><option value="0.3" selected>Medium</option><option value="0.55">Strong</option></select></label>'
          '<label class="opt">Angle <select id="wangle"><option value="diag">Diagonal</option><option value="flat">Horizontal</option></select></label>')
SIGNUI = '''<div id="signer" hidden>
      <div style="margin-top:12px"><b>1. Your signature</b><canvas id="pad" class="sig-pad"></canvas>
        <div class="row" style="gap:8px;margin-top:8px"><input id="typed" placeholder="…or type your name" style="font-size:15px;padding:8px 10px;border:1px solid var(--line);border-radius:8px;width:200px">
        <input id="ink" type="color" value="#1d2b8f" title="Ink colour"><button class="btn small ghost" id="clear" type="button">Clear</button></div></div>
      <p style="margin:18px 0 8px"><b>2. Click on the page to place it</b> <span class="hint">— drag to move, drag the corner ◢ to resize, ✕ to delete</span></p>
      <div class="sig-tools">
        <div class="sizer"><span>Signature size</span><button type="button" id="sigsmaller" title="Smaller">−</button><input type="range" id="sigsize" min="6" max="70" value="26" aria-label="Signature size"><button type="button" id="sigbigger" title="Bigger">+</button></div>
        <button class="btn small ghost" type="button" id="undo">↶ Undo last</button>
        <span class="pager"><button class="btn small ghost" type="button" id="prev">◀ Prev</button><span id="pageno"></span><button class="btn small ghost" type="button" id="next">Next ▶</button></span>
      </div>
      <div class="sig-wrap"><div id="sheet" class="sig-sheet"></div></div>
      <p class="center"><button class="btn" id="save" type="button" hidden>Save signed PDF</button></p>
    </div>'''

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
   kind='pdf2img', key='pdf to jpg', howto='convert PDF to JPG'),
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
   kind='split', key='split pdf', howto='split a PDF'),
 'compress-pdf': dict(
   title='Compress PDF – Reduce PDF Size to 100KB, 200KB, 1MB Free, No Upload | PDFfoto',
   desc='Compress PDF files online for free and make them small enough for email and upload forms. Three compression levels. Runs in your browser - no upload, no watermark.',
   h1='Compress PDF', sub='Shrink large PDFs for email and online forms. Choose how strong the compression should be.', badge='🔒 Compressed on your device · nothing uploaded',
   opts='''<label class="opt">Compression <select id="level"><option value="150:0.75">Recommended (good quality)</option><option value="110:0.6" selected>Strong (smaller file)</option><option value="72:0.45">Extreme (smallest file)</option></select></label>
    <label class="opt">Max file size <select id="target"><option value="0">No limit</option><option value="102400">100 KB</option><option value="204800">200 KB</option><option value="307200">300 KB</option><option value="512000">500 KB</option><option value="1048576">1 MB</option><option value="2097152">2 MB</option><option value="5242880">5 MB</option><option value="10485760">10 MB</option></select></label>''',
   steps=['Drop your PDF into the box above.', 'Pick a compression level. Strong works for most email and upload limits.', 'Download the smaller PDF.'],
   faq=[('How do I reduce the size of a PDF?', 'Drop the PDF on this page, choose a compression level and download the result.'),
        ('How do I compress a PDF to 100 KB, 200 KB or 1 MB?', 'Choose the size in “Max file size” before dropping your PDF. The tool tries stronger settings until the file fits, and tells you if a PDF cannot get that small.'),
        ('Will the text still be selectable?', 'No. To get large savings, each page is turned into an optimized image, so text cannot be selected or searched afterwards. Keep your original if you need editable text.'),
        ('Is my PDF uploaded?', 'No. Compression runs in your browser, so contracts and IDs stay on your device.'),
        ('What if the file gets bigger?', 'Some PDFs are already optimized. In that case we keep your original and suggest a stronger level.')],
   kind='compress', key='compress pdf', howto='compress a PDF'),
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
'rotate-pdf': dict(
   title='Rotate PDF – Rotate Pages Online Free, Save Permanently, No Upload | PDFfoto',
   desc='Rotate PDF pages online for free: all pages, odd/even pages or chosen pages, 90° or 180°, and save the PDF permanently. Runs in your browser - no upload.',
   h1='Rotate PDF', sub='Turn sideways or upside-down pages the right way and save the PDF.', badge='🔒 Rotated on your device · nothing uploaded',
   opts=ANGLE + WHICH,
   steps=['Choose the rotation and which pages to turn.', 'Drop your PDF into the box.', 'The rotated PDF downloads automatically.'],
   faq=[('How do I rotate a PDF and save it?', 'Choose 90° right, 90° left or 180°, drop the PDF, and the rotated copy downloads. The rotation is saved in the file, not just the view.'),
        ('Can I rotate only some pages?', 'Yes. Choose odd pages, even pages, or type page numbers such as 2, 5-7.'),
        ('Is my PDF uploaded?', 'No. Everything happens in your browser.')],
   kind='rotate', key='rotate a PDF'),
 'organize-pdf': dict(
   title='Rearrange PDF Pages Online Free – Organize, Reorder, Delete & Rotate | PDFfoto',
   desc='Rearrange PDF pages by drag and drop, delete pages you do not need and rotate single pages. Free, in your browser, no upload, no watermark.',
   h1='Organize PDF', sub='Drag pages into a new order, delete pages and rotate single pages.', badge='🔒 Edited on your device · nothing uploaded',
   opts='', extra='<div class="thumbs" id="pages"></div><p class="center"><button class="btn" id="save" type="button" hidden>Save PDF</button></p>',
   steps=['Drop your PDF into the box.', 'Drag thumbnails to reorder; use ⟳ to rotate and ✕ to delete a page.', 'Click Save PDF.'],
   faq=[('How do I delete pages from a PDF?', 'Drop the PDF, click ✕ on the pages you do not want, then click Save PDF.'),
        ('How do I change the order of PDF pages?', 'Drag a page thumbnail onto the position you want, or use the ← → buttons.'),
        ('Is my PDF uploaded?', 'No. Pages are rearranged in your browser.')],
   kind='organize', key='organize PDF pages'),
 'add-page-numbers-pdf': dict(
   title='Add Page Numbers to PDF – Free Online, Choose Position & Format | PDFfoto',
   desc='Add page numbers to a PDF for free. Choose position, format (1, Page 1, Page 1 of 10, 1/10), start number and size. Runs in your browser - no upload.',
   h1='Add Page Numbers to PDF', sub='Number your PDF pages in the position and style you need.', badge='🔒 Numbered on your device · nothing uploaded',
   opts=NUMOPTS + WHICH,
   steps=['Choose the position, format and starting number.', 'Drop your PDF into the box.', 'The numbered PDF downloads automatically.'],
   faq=[('How do I add page numbers to a PDF?', 'Pick a position and format, drop the PDF and download the numbered copy.'),
        ('Can I skip the cover page?', 'Yes. Choose “Pages” → custom, type 2-999, and set the start number to 1 so the second page shows 1.'),
        ('Is my PDF uploaded?', 'No. Numbers are added in your browser.')],
   kind='numbers', key='add page numbers to a PDF'),
 'watermark-pdf': dict(
   title='Add Watermark to PDF – Text Watermark Online Free, No Upload | PDFfoto',
   desc='Add a text watermark such as CONFIDENTIAL, DRAFT or COPY to every page of a PDF. Any language, any colour, adjustable size and transparency. Free, no upload.',
   h1='Add Watermark to PDF', sub='Stamp CONFIDENTIAL, DRAFT, COPY or your own text across your PDF pages.', badge='🔒 Stamped on your device · nothing uploaded',
   opts=WMOPTS + WHICH,
   steps=['Type the watermark text and choose colour, size and transparency.', 'Drop your PDF into the box.', 'The watermarked PDF downloads automatically.'],
   faq=[('How do I add a watermark to a PDF?', 'Type the text, choose the style, then drop your PDF. Every selected page gets the watermark.'),
        ('Can I watermark ID copies?', 'Yes. Stamping copies of an ID or passport with “Only for … application” makes them harder to misuse.'),
        ('Does it support Chinese, Thai or Korean text?', 'Yes. Any language that your device can display works.'),
        ('Can this remove a watermark?', 'No. This tool only adds watermarks.')],
   kind='watermark', key='add a watermark to a PDF'),
 'sign-pdf': dict(
   title='Sign PDF Online Free – Add Signature to PDF, E-Sign Without Upload | PDFfoto',
   desc='Sign a PDF for free: draw or type your signature and click to place it on any page. Your document never leaves your device. No sign-up, no watermark.',
   h1='Sign PDF', sub='Draw or type your signature and place it anywhere on your PDF.', badge='🔒 Signed on your device · nothing uploaded',
   opts='', extra=SIGNUI,
   steps=['Drop your PDF into the box.', 'Draw your signature, or type your name.', 'Click on the page where the signature goes, then click Save PDF.'],
   faq=[('How do I add a signature to a PDF?', 'Drop the PDF, draw your signature with a mouse or finger (or type your name), click where it should go and save. It works in Chrome, Edge, Safari and on iPhone and Android.'),
        ('How do I sign a PDF online for free?', 'Drop the PDF, draw or type your signature, click where it should appear and save. No account is needed.'),
        ('Is this a legally binding e-signature?', 'It adds a picture of your signature, which many everyday forms accept. Some contracts require a certified digital signature service; check what the recipient needs.'),
        ('Is my document uploaded?', 'No. The PDF and your signature stay on your device.')],
   kind='sign', key='sign a PDF'),
 'pdf-to-text': dict(
   title='PDF to Text – Extract Text from PDF Online Free, No Upload | PDFfoto',
   desc='Extract all text from a PDF and copy it or download it as a .txt file. Free, fast and private: runs in your browser with no upload.',
   h1='PDF to Text', sub='Pull the text out of a PDF to copy, edit or search it.', badge='🔒 Extracted on your device · nothing uploaded',
   opts='', extra='<div id="textout" hidden><textarea id="txt" style="width:100%;height:320px;margin-top:12px;font:14px/1.5 ui-monospace,Menlo,monospace;padding:10px;border:1px solid var(--line);border-radius:10px"></textarea><p class="center"><button class="btn small" id="copy" type="button">Copy text</button></p></div>',
   steps=['Drop your PDF into the box.', 'The text of every page appears below.', 'Copy it or download it as a .txt file.'],
   faq=[('How do I copy text from a PDF?', 'Drop the PDF here and click Copy text, or download the .txt file.'),
        ('Why is no text found?', 'Scanned PDFs are pictures of pages and contain no text. They need OCR, which this tool does not do.'),
        ('Is my PDF uploaded?', 'No. Text is extracted in your browser.')],
   kind='pdf2text', key='convert PDF to text'),
}


def page(slug, T):
    steps = ''.join(f'<li>{s}</li>' for s in T['steps'])
    faq = ''.join(f'<h3>{q}</h3><p>{a}</p>' for q, a in T['faq'])
    ld = [{'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in T['faq']]},
          {'@context': 'https://schema.org', '@type': 'WebApplication', 'name': f'{BRAND} {T["h1"]}', 'url': f'{SITE}/{slug}.html',
           'applicationCategory': 'BusinessApplication', 'operatingSystem': 'Any (web browser)', 'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'USD'}}]
    others = ' · '.join(f'<a href="{x}.html">{TOOLS[x]["h1"]}</a>' for x in TOOLS if x != slug) + ' · <a href="merge-pdf.html">Merge PDF</a> · <a href="jpg-to-pdf.html">JPG to PDF</a>'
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
  {f'<div class="panel row" style="justify-content:center;margin-bottom:16px">{T["opts"]}</div>' if T['opts'] else ''}
  <div class="drop" id="drop">
    <strong>{T.get('drop', 'Drop a PDF here or click to choose')}</strong>
    <span style="color:var(--muted)">{T.get('dropsub', 'Works offline after the first visit')}</span>
  </div>
  <input type="file" id="file" accept="{T.get('accept', 'application/pdf,.pdf')}" hidden>
  <div class="panel" id="work" hidden>
    <div class="status" id="status"></div>
    <div class="bar"><i id="bar"></i></div>
    <ul class="filelist" id="list" style="margin-top:14px"></ul>
    {T.get('extra', '')}
  </div>
  <div class="ad-slot"><!-- ADSENSE ad unit --> Ad</div>
  <section class="content">
    <h2>How to {T.get('howto', T['key'])} online</h2>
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
