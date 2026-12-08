"""robots.txt, 404.html, IndexNow key, llms-full.txt. Run after build_home.py, before finalize.py."""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from build_pages import NAV, FOOT, SITE, BRAND, C, label  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
INDEXNOW_KEY = '7f3c9a1e5b2d4c8f9e0a6b1d2c3e4f5a'

(ROOT / 'robots.txt').write_text(f'''# {BRAND} welcomes search engines and AI assistants.
User-agent: *
Allow: /
Disallow: /my-files.html

# AI / answer engines (explicitly allowed)
User-agent: GPTBot
Allow: /
User-agent: OAI-SearchBot
Allow: /
User-agent: ChatGPT-User
Allow: /
User-agent: ClaudeBot
Allow: /
User-agent: Claude-SearchBot
Allow: /
User-agent: PerplexityBot
Allow: /
User-agent: Google-Extended
Allow: /
User-agent: Applebot-Extended
Allow: /
User-agent: Bingbot
Allow: /

Sitemap: {SITE}/sitemap.xml
''')

(ROOT / f'{INDEXNOW_KEY}.txt').write_text(INDEXNOW_KEY)

(ROOT / '404.html').write_text(f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<base href="/"><title>Page not found | {BRAND}</title><meta name="robots" content="noindex">
<link rel="icon" href="favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="assets/style.css"></head>
<body>{NAV}<main><h1>Page not found</h1><p class="sub">The page you were looking for doesn't exist. Try one of these:</p>
<div class="grid"><a class="card" href="id-photo.html"><h3>🪪 Passport &amp; ID Photo</h3></a><a class="card" href="image-converter.html"><h3>🔄 Image Converter</h3></a>
<a class="card" href="remove-background.html"><h3>✂️ Remove Background</h3></a><a class="card" href="merge-pdf.html"><h3>📎 Merge PDF</h3></a></div></main>{FOOT}</body></html>
''')

# llms-full.txt: every photo spec as plain text, easy for AI engines to quote with a link.
lines = [f'# {BRAND} – passport, visa and ID photo sizes for {len(C)} countries', '',
         f'Source: {SITE}/passport-photo/ . Free browser-based maker for every format below; photos are never uploaded.',
         'Sizes: width x height in millimetres; digital size in pixels. Always confirm with the issuing authority.', '']
for c in C:
    lines.append(f'## {c["name"]}' + (f' (official: {c["official"]})' if c['official'] else ''))
    for d in c['documents']:
        lines.append(f'- {label(c, d)}: {d["widthMm"]}x{d["heightMm"]} mm, {d["widthPx"]}x{d["heightPx"]} px, background: {d["background"]}, head ~{d["headMm"]} mm. Maker: {SITE}/passport-photo/{d["slug"]}.html')
    lines.append('')
(ROOT / 'llms-full.txt').write_text('\n'.join(lines))
llms_tools = f'\n## PDF tools\n- [PDF to JPG]({SITE}/pdf-to-jpg.html)\n- [Compress PDF]({SITE}/compress-pdf.html)\n- [Split PDF]({SITE}/split-pdf.html)\n- [Merge PDF]({SITE}/merge-pdf.html)\n- [JPG to PDF]({SITE}/jpg-to-pdf.html)\n- [Word to PDF]({SITE}/word-to-pdf.html)\n- [Sign PDF]({SITE}/sign-pdf.html)\n- [Organize PDF]({SITE}/organize-pdf.html)\n- [Rotate PDF]({SITE}/rotate-pdf.html)\n- [Add page numbers to PDF]({SITE}/add-page-numbers-pdf.html)\n- [Add watermark to PDF]({SITE}/watermark-pdf.html)\n- [PDF to Text]({SITE}/pdf-to-text.html)\n\n## Photo editing\n- [Remove objects from photo (AI eraser)]({SITE}/remove-objects.html)\n- [Resize image (pixels, cm, KB)]({SITE}/resize-image.html)\n- [Add watermark to photo]({SITE}/add-watermark-to-photo.html)\n- [Compress image to 20KB/50KB/100KB]({SITE}/compress-image.html)\n\n## Calculators (installable)\n- [Percentage]({SITE}/calc/percentage-calculator.html)\n- [Age]({SITE}/calc/age-calculator.html)\n- [Days between dates]({SITE}/calc/days-between-dates.html)\n- [BMI]({SITE}/calc/bmi-calculator.html)\n- [Loan and mortgage]({SITE}/calc/loan-calculator.html)\n- [Compound interest]({SITE}/calc/compound-interest-calculator.html)\n- [Discount]({SITE}/calc/discount-calculator.html)\n- [Tip and split bill]({SITE}/calc/tip-calculator.html)\n- [Work hours]({SITE}/calc/hours-calculator.html)\n'
llms = (ROOT / 'llms.txt').read_text()
if 'llms-full.txt' not in llms:
    (ROOT / 'llms.txt').write_text(llms + llms_tools + f'\n## Full data\n- [All photo specifications as text]({SITE}/llms-full.txt)\n')
print('extras written; IndexNow key', INDEXNOW_KEY)
