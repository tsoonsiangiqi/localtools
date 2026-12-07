"""Build localized pages (zh, ms, th, ko) from the English pages + translations. Run after English pages, before finalize."""
import json, pathlib, re, html, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from i18n_strings import LANGS, HTML_LANG, UI, DOC, LOCAL_DOCS, BG, CONV_PAIRS
from i18n_pages import T

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = 'https://pdffoto.com'
SPECS = json.loads((ROOT / 'assets/specs.json').read_text())['countries']
BYSLUG = {d['slug']: (c, d) for c in SPECS for d in c['documents']}
NAMES = {'heic': 'HEIC', 'jpg': 'JPG', 'png': 'PNG', 'webp': 'WebP', 'pdf': 'PDF'}
TOOLS = ['id-photo', 'image-converter', 'remove-background', 'compress-image', 'merge-pdf', 'jpg-to-pdf']
UI_SORTED = sorted(UI, key=lambda t: -len(t[0]))
e = html.escape
hreflang = {}  # english path -> {lang: path}


def ui(s, li):
    for row in UI_SORTED:
        s = s.replace(row[0], row[li + 1])
    return s


def fmt(x, **kw):
    if isinstance(x, list):
        return [fmt(i, **kw) for i in x]
    if isinstance(x, tuple):
        return tuple(fmt(i, **kw) for i in x)
    if isinstance(x, dict):
        return {k: fmt(v, **kw) for k, v in x.items()}
    return x.format(link='{link}', **kw) if isinstance(x, str) else x


def faq_ld(items):
    return {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': re.sub('<[^>]+>', '', q), 'acceptedAnswer': {'@type': 'Answer', 'text': re.sub('<[^>]+>', '', a)}} for q, a in items]}


def faq_html(items):
    return ''.join(f'<h3>{q}</h3><p>{a}</p>' for q, a in items)


def localize(src_rel, out_rel, lang, title, desc, h1, sub, section, ld):
    li = LANGS.index(lang)
    s = (ROOT / src_rel).read_text()
    s = re.sub(r'<html lang="[^"]*">', f'<html lang="{HTML_LANG[lang]}">', s, count=1)
    base = '../' * out_rel.count('/')
    s = re.sub(r'<base href="[^"]*">\n?', '', s)
    s = s.replace('<meta charset="utf-8">', f'<meta charset="utf-8">\n<base href="{base}">', 1)
    s = re.sub(r'<title>.*?</title>', f'<title>{title}</title>', s, count=1, flags=re.S)
    s = re.sub(r'<meta name="description" content=".*?">', f'<meta name="description" content="{e(desc, quote=True)}">', s, count=1)
    canon = SITE + '/' + out_rel.replace('index.html', '')
    s = re.sub(r'<link rel="canonical" href=".*?">', f'<link rel="canonical" href="{canon}">', s, count=1)
    s = re.sub(r'<script type="application/ld\+json">.*?</script>\n?', '', s, flags=re.S)
    s = s.replace('</head>', f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>\n</head>', 1)
    s = re.sub(r'<h1>.*?</h1>', f'<h1>{h1}</h1>', s, count=1, flags=re.S)
    s = re.sub(r'<p class="sub">.*?</p>', f'<p class="sub">{sub}</p>', s, count=1, flags=re.S)
    s = re.sub(r'<section class="content">.*?</section>', section.replace('\\', '\\\\'), s, count=1, flags=re.S)
    s = ui(s, li)
    # internal links + scripts -> localized versions
    for t in TOOLS:
        s = s.replace(f'href="{t}.html"', f'href="{lang}/{t}.html"').replace(f"'{t}.html'", f"'{lang}/{t}.html'")
    s = s.replace('class="logo" href="index.html"', f'class="logo" href="{lang}/"')
    for m in ('idphoto', 'convert', 'common'):
        s = s.replace(f"'./assets/{m}.js'", f"'./assets/i18n/{lang}/{m}.js'")
    out = ROOT / out_rel
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(s)
    hreflang.setdefault(src_rel, {})[lang] = out_rel


def tool_section(P, lang):
    steps = ''.join(f'<li>{x}</li>' for x in P['steps'])
    return f'<section class="content"><h2>{P["howto"]}</h2><ol>{steps}</ol><h2>FAQ</h2>{faq_html(P["faq"])}</section>'


for lang in LANGS:
    li = LANGS.index(lang)
    L = T[lang]
    # ---- JS module copies ----
    jsdir = ROOT / 'assets/i18n' / lang
    jsdir.mkdir(parents=True, exist_ok=True)
    for m in ('common', 'idphoto', 'convert'):
        s = (ROOT / f'assets/{m}.js').read_text()
        s = s.replace("from './analytics.js'", "from '../../analytics.js'")
        s = s.replace("new URL('specs.json', import.meta.url)", "new URL('../../specs.json', import.meta.url)")
        (jsdir / f'{m}.js').write_text(ui(s, li))

    def docs_links(exclude=None):
        return ''.join(f'<li><a href="{lang}/passport-photo/{s}.html">{DOC[s][li]}</a> — {BYSLUG[s][1]["widthMm"]}×{BYSLUG[s][1]["heightMm"]} mm</li>'
                       for s in LOCAL_DOCS[lang] if s != exclude)

    # ---- ID photo ----
    P = L['id-photo']
    sec = f'<section class="content"><h2>{P["howto"]}</h2><ol>{"".join(f"<li>{x}</li>" for x in P["steps"])}</ol><h2>{P["local"]}</h2><ul>{docs_links()}</ul><h2>FAQ</h2>{faq_html(P["faq"])}</section>'
    localize('id-photo.html', f'{lang}/id-photo.html', lang, P['title'], P['desc'], P['h1'], P['sub'], sec, faq_ld(P['faq']))

    # ---- simple tools ----
    for t in ('remove-background', 'compress-image', 'merge-pdf', 'jpg-to-pdf'):
        P = L[t]
        localize(f'{t}.html', f'{lang}/{t}.html', lang, P['title'], P['desc'], P['h1'], P['sub'], tool_section(P, lang), faq_ld(P['faq']))

    # ---- converter + pairs ----
    pairs_links = ' · '.join(f'<a href="{lang}/convert/{a}-to-{b}.html">{fmt(L["pair"]["h1"], A=NAMES[a], B=NAMES[b])}</a>' for a, b in CONV_PAIRS)
    P = L['image-converter']
    localize('image-converter.html', f'{lang}/image-converter.html', lang, P['title'], P['desc'], P['h1'], P['sub'],
             f'<section class="content"><h2>{L["home"]["conv"]}</h2><p>{pairs_links}</p></section>', {'@context': 'https://schema.org', '@type': 'WebApplication', 'name': P['h1'], 'applicationCategory': 'MultimediaApplication', 'operatingSystem': 'Any'})
    for a, b in CONV_PAIRS:
        P = fmt(L['pair'], A=NAMES[a], B=NAMES[b])
        sec = tool_section(P, lang).replace('</section>', f'<p>{pairs_links}</p></section>')
        localize(f'convert/{a}-to-{b}.html', f'{lang}/convert/{a}-to-{b}.html', lang, P['title'], P['desc'], P['h1'], P['sub'], sec, faq_ld(P['faq']))

    # ---- local passport/visa pages ----
    D = L['doc']
    for slug in LOCAL_DOCS[lang]:
        c, d = BYSLUG[slug]
        kw = dict(L=DOC[slug][li], w=d['widthMm'], h=d['heightMm'], inch=f'{d["widthMm"]/25.4:.2f}×{d["heightMm"]/25.4:.2f} in',
                  px=f'{d["widthPx"]}×{d["heightPx"]}', bg=BG.get(d['bgColorLabel'], (d['bgColorLabel'],) * 4)[li], head=d['headMm'])
        P = fmt(D, **kw)
        link = f'<a href="{c["official"]}" rel="noopener">{e(c["official"])}</a>' if c['official'] else '—'
        rows = ''.join(f'<tr><td style="padding:6px 0"><b>{lbl}</b></td><td>{val}</td></tr>' for lbl, val in zip(P['rows'], [
            f'{kw["w"]} × {kw["h"]} mm ({kw["inch"]})', f'{kw["px"]} px', kw['bg'], P['head']]))
        reqs = ''.join(f'<li>{e(r)}</li>' for r in d['requirements'])
        sec = (f'<section class="content"><h2>{P["h2"]}</h2><table style="border-collapse:collapse;width:100%;font-size:15px">{rows}</table>'
               f'<h3>{P["reqs"]}</h3><ul>{reqs}</ul><p>{P["official"].replace("{link}", link)}</p>'
               f'<h2>{P["howto"]}</h2><ol>{"".join(f"<li>{x}</li>" for x in P["steps"])}</ol>'
               f'<h2>FAQ</h2>{faq_html(P["faq"])}<h2>{P["others"]}</h2><ul>{docs_links(slug)}</ul>'
               f'<p><a href="passport-photo/">{P["back"]}</a></p></section>')
        localize(f'passport-photo/{slug}.html', f'{lang}/passport-photo/{slug}.html', lang, P['title'], P['desc'], P['h1'], P['sub'], sec, faq_ld(P['faq']))

    # ---- home ----
    H = L['home']
    hrefs = ['id-photo.html', 'image-converter.html', 'remove-background.html', 'compress-image.html', 'merge-pdf.html', 'jpg-to-pdf.html', 'my-files.html']
    icons = ['🪪', '🔄', '✂️', '🗜️', '📎', '🖼️', '🗂️']
    cards = ''.join(f'<a class="card" href="{(lang + "/") if h != "my-files.html" else ""}{h}"{" style=\"border-color:var(--brand)\"" if i == 0 else ""}><div class="ic">{icons[i]}</div><h3>{H["cards"][i][0]}</h3><p>{H["cards"][i][1]}</p></a>' for i, h in enumerate(hrefs) if h != 'jpg-to-pdf.html')
    pop = ''.join(f'<a href="{lang}/passport-photo/{s}.html">{BYSLUG[s][0]["flag"]} {DOC[s][li]} <small>{BYSLUG[s][1]["widthMm"]}×{BYSLUG[s][1]["heightMm"]} mm</small></a>' for s in LOCAL_DOCS[lang])
    conv = ''.join(f'<a href="{lang}/convert/{a}-to-{b}.html">{NAMES[a]} → {NAMES[b]}</a>' for a, b in CONV_PAIRS)
    sec = (f'<section class="content"><h2>{H["pop"]}</h2><div class="pills">{pop}</div><h2>{H["conv"]}</h2><div class="pills">{conv}</div></section>'
           f'<div class="ad-slot"><!-- ADSENSE ad unit --> Ad</div>'
           f'<section class="content"><h2>{H["why"]}</h2>{"".join(f"<p>{p}</p>" for p in H["whyp"])}<h2>FAQ</h2>{faq_html(H["faq"])}</section>')
    s = (ROOT / 'index.html').read_text()
    s = re.sub(r'<div class="grid">.*?</div>\n', f'<div class="grid">{cards}</div>\n', s, count=1, flags=re.S)
    s = re.sub(r'<section class="content">.*</section>', sec.replace('\\', '\\\\'), s, count=1, flags=re.S)  # replace both sections + ad
    s = s.replace("import './assets/common.js';", f"import './assets/i18n/{lang}/common.js';")
    (ROOT / f'{lang}').mkdir(exist_ok=True)
    (ROOT / f'{lang}/_home_src.html').write_text(s)
    localize(f'{lang}/_home_src.html', f'{lang}/index.html', lang, H['title'], H['desc'], H['h1'], H['sub'],
             re.search(r'<section class="content">.*?</section>', sec, re.S).group(0),
             {'@context': 'https://schema.org', '@type': 'WebSite', 'name': 'PDFfoto', 'url': f'{SITE}/{lang}/', 'inLanguage': HTML_LANG[lang]})
    (ROOT / f'{lang}/_home_src.html').unlink()
    hreflang.setdefault('index.html', {})[lang] = f'{lang}/index.html'
    hreflang.pop(f'{lang}/_home_src.html', None)

(ROOT / 'data').mkdir(exist_ok=True)
(ROOT / 'data/hreflang.json').write_text(json.dumps(hreflang, indent=1, ensure_ascii=False))
print('localized pages:', sum(len(v) for v in hreflang.values()))
