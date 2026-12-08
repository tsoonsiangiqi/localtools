"""Keyword landing pages: long-tail English pages (e.g. "compress pdf to 200kb", "2x2 photo") and pages for the
biggest non-English keywords (es, pt, id, fr, de). Each page is the real tool (copied from its base page) with its own
title, intro, steps and FAQ, plus a preset (window.PF_PRESET) so the tool opens with the right settings.
Run after the base pages are built and before finalize.py."""
import json, re, html, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from landing_data import EN, INTL, UI  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = 'https://pdffoto.com'
e = html.escape


def section(P):
    steps = ''.join(f'<li>{s}</li>' for s in P['steps'])
    faq = ''.join(f'<h3>{q}</h3><p>{a}</p>' for q, a in P['faq'])
    rel = ' · '.join(f'<a href="{h}">{t}</a>' for h, t in P.get('related', []))
    return (f'<section class="content"><p class="answer">{P["answer"]}</p>'
            f'<h2>{P["howto"]}</h2><ol>{steps}</ol><h2>{P.get("faqh", "FAQ")}</h2>{faq}'
            + (f'<h2>{P.get("relh", "Related tools")}</h2><p>{rel}</p>' if rel else '') + '</section>')


def build(path, P, lang='en'):
    base = (ROOT / P['base']).read_text()
    s = re.sub(r'<!-- popular -->.*?<!-- /popular -->', '', base, flags=re.S)
    # head
    s = re.sub(r'<title>.*?</title>', f'<title>{e(P["title"])}</title>', s, count=1, flags=re.S)
    s = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{e(P["desc"])}">', s, count=1)
    s = re.sub(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{SITE}/{path}">', s, count=1)
    s = re.sub(r'<!-- social -->.*?<!-- /social -->\n?', '', s, flags=re.S)       # finalize.py rebuilds it
    s = re.sub(r'<link rel="alternate" hreflang=[^>]*>\n?', '', s)
    s = re.sub(r'<html lang="[^"]*">', f'<html lang="{lang}">', s, count=1)
    depth = path.count('/')
    s = re.sub(r'<base href="[^"]*">\n?', '', s)
    if depth:
        s = s.replace('<meta charset="utf-8">', '<meta charset="utf-8">\n<base href="' + '../' * depth + '">', 1)
    ld = [{'@context': 'https://schema.org', '@type': 'FAQPage', 'inLanguage': lang, 'mainEntity': [
              {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': re.sub('<[^>]+>', '', a)}} for q, a in P['faq']]},
          {'@context': 'https://schema.org', '@type': 'WebApplication', 'name': P['h1'], 'url': f'{SITE}/{path}', 'inLanguage': lang,
           'applicationCategory': 'UtilitiesApplication', 'operatingSystem': 'Any (web browser)', 'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'USD'}}]
    s = re.sub(r'<script type="application/ld\+json">.*?</script>', lambda m: f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>', s, count=1, flags=re.S)
    # body
    s = re.sub(r'<h1>.*?</h1>', f'<h1>{P["h1"]}</h1>', s, count=1, flags=re.S)
    s = re.sub(r'<p class="sub">.*?</p>', f'<p class="sub">{P["sub"]}</p>', s, count=1, flags=re.S)
    s = re.sub(r'<section class="content">.*?</section>(?=\s*</main>)', lambda m: section(P), s, count=1, flags=re.S)
    if lang in UI:                                         # translate the tool's visible labels (markup only, not scripts)
        i = s.index('<main>'); j = s.index('<script', i) if '<script' in s[i:] else len(s)
        body = s[i:j]
        for a, b in sorted(UI[lang].items(), key=lambda kv: -len(kv[0])):
            body = body.replace(a, b)
        s = s[:i] + body + s[j:]
    if P.get('preset'):
        s = s.replace('<script type="module">', f'<script>window.PF_PRESET={json.dumps(P["preset"])};</script>\n<script type="module">', 1)
    out = ROOT / path
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(s)


n = 0
for path, P in EN.items():
    build(path, P); n += 1
groups = {}
for lang, pages in INTL.items():
    for path, P in pages.items():
        build(f'{lang}/{path}', P, lang); n += 1
        if P.get('en'):
            groups.setdefault(P['en'], {})[lang] = f'{lang}/{path}'
# internal links: each base tool page lists its keyword pages ("Popular: compress PDF to 200 KB · …")
by_base = {}
for path, P in EN.items():
    by_base.setdefault(P['base'], []).append((path, P['h1']))
for base, items in by_base.items():
    bp = ROOT / base
    t = re.sub(r'<!-- popular -->.*?<!-- /popular -->', '', bp.read_text(), flags=re.S)
    pre = '../' if '/' in base and '<base' not in t else ''
    links = ' · '.join(f'<a href="{pre}{h}">{e(n)}</a>' for h, n in items)
    t = re.sub(r'(<section class="content">.*?)(</section>)', lambda m: m.group(1) + f'<!-- popular --><h2>Popular</h2><p>{links}</p><!-- /popular -->' + m.group(2), t, count=1, flags=re.S)
    bp.write_text(t)

# merge into hreflang groups used by finalize.py
hp = ROOT / 'data/hreflang.json'
h = json.loads(hp.read_text()) if hp.exists() else {}
for en, langs in groups.items():
    h.setdefault(en, {}).update(langs)
hp.write_text(json.dumps(h, ensure_ascii=False, indent=1))
print('landing pages:', n)

# llms.txt: list keyword pages so AI assistants can cite the exact tool
lp = ROOT / 'llms.txt'
t = re.sub(r'\n## Popular tasks\n.*?(?=\n## |\Z)', '', lp.read_text(), flags=re.S)
t += '\n## Popular tasks\n' + ''.join(f'- [{P["h1"]}]({SITE}/{path}): {P["desc"]}\n' for path, P in EN.items())
t += ''.join(f'- [{P["h1"]}]({SITE}/{lang}/{path}) ({lang})\n' for lang, pages in INTL.items() for path, P in pages.items())
lp.write_text(t)
