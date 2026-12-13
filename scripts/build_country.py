"""Popular by Country: country/index.html + country/<id>.html for every country in assets/specs.json, and
local-language versions (<lang>/country/<id>.html) for countries listed in country_i18n.TARGETS, linked by hreflang.
Each hub: top tasks (researched forms first, then official photo sizes, then everyday tools), ready-to-use resizer
cards, spec table, FAQ and structured data. Run after build_exam.py and before finalize.py."""
import copy, json, pathlib, re, sys
from html import escape as e
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from build_pages import NAV, FOOT, SITE, BRAND  # noqa: E402
from country_forms import FORMS  # noqa: E402
from country_i18n import TARGETS, EN, L as LANGS, FORMS_L, SW  # noqa: E402
from lang_meta import HTML_LANG, NATIVE as LANG_NATIVE, SWITCH as LANG_SWITCH, RTL  # noqa: E402
LANG_SWITCH.update(SW)
from i18n_strings import LANGS as UI_LANGS, UI  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = json.loads((ROOT / 'assets/specs.json').read_text())
COUNTRIES = [c for c in DATA['countries'] if c['id'] != 'schengen']
SCHENGEN = next((c for c in DATA['countries'] if c['id'] == 'schengen'), None)
EU_SCHENGEN = {'austria', 'belgium', 'croatia', 'czech-republic', 'denmark', 'estonia', 'finland', 'france', 'germany', 'greece', 'hungary', 'iceland', 'italy',
               'latvia', 'lithuania', 'malta', 'netherlands', 'norway', 'poland', 'portugal', 'slovakia', 'slovenia', 'spain', 'sweden', 'switzerland', 'bulgaria', 'romania'}
NAME_FIX = {'us': 'United States', 'uk': 'United Kingdom', 'uae': 'United Arab Emirates', 'bosnia': 'Bosnia and Herzegovina'}
EVERYDAY_LINKS = ['compress-pdf.html', 'jpg-to-pdf.html', 'compress-image.html', 'passport-photo-background-change.html', 'convert/heic-to-jpg.html', 'sign-pdf.html']
SCH = {'es': ('Foto de visa Schengen', '{w}×{h} mm para visas a {n} y al espacio Schengen.'), 'fr': ('Photo de visa Schengen', '{w}×{h} mm pour les visas vers {n} et l’espace Schengen.'),
       'de': ('Schengen-Visumfoto', '{w}×{h} mm für Visa nach {n} und in den Schengen-Raum.'), 'pt': ('Foto de visto Schengen', '{w}×{h} mm para vistos para {n} e o espaço Schengen.')}
HREF = json.loads((ROOT / 'data/hreflang.json').read_text()) if (ROOT / 'data/hreflang.json').exists() else {}
UI_SORTED = sorted(UI, key=lambda t: -len(t[0]))

# Articles and prepositions some country names need ("do Brasil", "pour la France", "in der Schweiz").
GRAMMAR = {
 'pt': [('de Brasil', 'do Brasil'), ('em Brasil', 'no Brasil'), ('para Brasil', 'para o Brasil')],
 'fr': [(f'{p} {n}', f'{p} {a}{n}') for p in ('pour', 'vers') for n, a in (('France', 'la '), ('Belgique', 'la '), ('Suisse', 'la '), ('Tunisie', 'la '),
        ('Maroc', 'le '), ('Sénégal', 'le '), ('Cameroun', 'le '), ('Canada', 'le '), ('Algérie', 'l’'))],
 'de': [('in Schweiz', 'in der Schweiz'), ('für Schweiz', 'für die Schweiz'), ('nach Schweiz', 'in die Schweiz')],
 'es': [('en República Dominicana', 'en la República Dominicana'), ('a República Dominicana', 'a la República Dominicana')],
}


def cname(c):
    return NAME_FIX.get(c['id'], c['name'])


def strings(lang):
    s = copy.deepcopy(EN)
    if lang != 'en':
        for k, v in LANGS[lang].items():
            if k == 'card': s['card'].update(v)
            else: s[k] = v
    if lang in SCH: s['schengen'], s['schengen_d'] = SCH[lang]
    return s


def doc_name(c, d, S, lang):
    name = d['name']
    if lang != 'en':
        for a, b in S['terms']:
            if name == a: return b
    for pre in (cname(c) + ' ', c['name'] + ' '):
        if name.startswith(pre) and len(name) > len(pre): name = name[len(pre):]
    first, _, rest = name.partition(' ')
    if rest and first.lower()[:4] == cname(c).lower()[:4]:      # "Indian Passport" -> "Passport"
        name = rest
    if lang == 'en': return name
    for a, b in S['terms']:
        name = name.replace(a, b)
    return name


def bgname(d, S):
    lab = d['bgColorLabel']
    return S['bg'].get(lab.lower(), lab.lower()) if S['bg'] else lab.lower()


def loc(href, lang):
    """Prefer the localized version of a page when one exists."""
    if lang == 'en': return href
    path, _, frag = href.partition('#')
    tgt = HREF.get(path, {}).get(lang)
    return (tgt or path) + ('#' + frag if frag else '')


def card(i, s, C):
    spec = f'{s["w"]}×{s["h"]} px · ' + (C['range'].format(a=s['min'], b=s['max']) if s['min'] else C['upto'].format(x=s['max'])) + ' · JPG'
    return f'''<div class="exam-card" data-slot="{i}">
      <h3>{e(s["label"])}</h3><p class="spec">{spec}</p>
      <div class="drop" tabindex="0" role="button"><strong>{e(s["btn"])}</strong><span style="color:var(--muted)">{e(C["hint"])}</span></div>
      <input type="file" accept="image/*,.heic,.heif" hidden>
      <div class="st status"></div>
      <div class="res" hidden><img alt="{e(s["label"])}"><div class="info"></div><button class="btn ghost dl" type="button">{e(C["again"])}</button></div>
      <p class="spec" style="margin-top:10px">{e(s["note"])}</p>
      <details><summary>{e(C["change"])}</summary>
        <label>{e(C["w"])} <input class="w" type="number" min="1" value="{s["w"]}"></label><label>{e(C["h"])} <input class="h" type="number" min="1" value="{s["h"]}"></label> px<br>
        <label>{e(C["mn"])} <input class="mn" type="number" min="0" value="{s["min"]}"></label><label>{e(C["mx"])} <input class="mx" type="number" min="1" value="{s["max"]}"></label> KB
      </details>
    </div>'''


def main_doc(c):
    docs = c['documents']
    return next((d for d in docs if 'passport' in d['id']), docs[0])


def localized_forms(cid, lang):
    forms = copy.deepcopy(FORMS.get(cid, []))
    for f, t in zip(forms, FORMS_L.get(lang, {}).get(cid, [])):
        for k in ('title', 'desc', 'faq'):
            if k in t: f[k] = t[k]
        for s, ts in zip(f.get('slots', []), t.get('slots', [])):
            s.update(ts)
    return forms


EVERYDAY_ICONS = ['🗜️', '📄', '📏', '🎨', '📱', '✍️']


def doc_icon(d):
    k = d['slug']
    if any(w in k for w in ('exam', 'job', 'application', 'cpns', 'psc', 'lok-sewa')): return '📝'
    if 'visa' in k or 'evoa' in k or 'entri' in k: return '✈️'
    if 'passport' in k: return '🛂'
    if 'licen' in k or 'driv' in k: return '🚗'
    if 'resid' in k or 'permit' in k or 'green' in k or 'pass' in k: return '🏠'
    return '🪪'


def slot_path(cid, s, lang):
    return (f'country/{cid}-{s["file"]}.html' if lang == 'en' else f'{lang}/country/{cid}-{s["file"]}.html')


def slot_spec(s, C):
    return f'{s["w"]}×{s["h"]} px · ' + (C['range'].format(a=s['min'], b=s['max']) if s['min'] else C['upto'].format(x=s['max'])) + ' · JPG'



def lang_switch(cid, lang):
    """Big, obvious language switcher: current language highlighted, others as buttons."""
    langs = ['en'] + [l for l in TARGETS if cid in TARGETS[l]]
    if len(langs) < 2: return ''
    label = LANG_SWITCH[lang] if lang == 'en' else f'{LANG_SWITCH[lang]} · Language'
    btns = ''.join(
        f'<span class="lb on" aria-current="true">{LANG_NATIVE[l]}</span>' if l == lang else
        f'<a class="lb" href="{"country" if l == "en" else l + "/country"}/{cid}.html" hreflang="{HTML_LANG[l]}" lang="{HTML_LANG[l]}">{LANG_NATIVE[l]}</a>'
        for l in langs)
    return f'<nav class="lang-switch" aria-label="Language"><span class="ll">🌐 {label}:</span>{btns}</nav>'

def hub(c, lang='en', n=None):
    S = strings(lang)
    C = S['card']
    n = n or cname(c)
    cid, flag = c['id'], c.get('flag', '')
    docs, md = c['documents'], main_doc(c)
    mdn = doc_name(c, md, S, lang)
    mdl = mdn if lang != 'en' else mdn.lower()
    forms = localized_forms(cid, lang)
    tasks = []
    for f in forms:
        if f.get('link'): tasks.append((f['title'], f['desc'], loc(f['link'], lang), '📝'))
        for sl in f.get('slots', []):
            tasks.append((sl['label'], slot_spec(sl, C), slot_path(cid, sl, lang if 'card' in LANGS.get(lang, {}) else 'en'), '✍️' if sl['mode'] == 'sign' else '🪪'))
        if not f.get('link') and not f.get('slots'): tasks.append((f['title'], f['desc'], '#forms', '📝'))
    seen = {t[2] for t in tasks}
    for d in docs:
        h = loc(f'passport-photo/{d["slug"]}.html', lang)
        if h in seen: continue
        kb = S['kb'].format(x=d['maxKB']) if d.get('maxKB') else ''
        dn = doc_name(c, d, S, lang)
        if n and dn.startswith(n) and dn.strip() != n: dn = dn[len(n):].strip(' -·')  # avoid '香港香港身份證'
        nn = '' if (dn.split() and n and dn.split()[0] in n.split()) else n   # 'Emirates ID' for UAE
        tasks.append((' '.join(S['doctask'].format(n=nn, doc=dn).split()),
                      S['docdesc'].format(w=d['widthMm'], h=d['heightMm'], pw=d['widthPx'], ph=d['heightPx'], bg=bgname(d, S), kb=kb), h, doc_icon(d)))
    if cid in EU_SCHENGEN and SCHENGEN:
        sd = SCHENGEN['documents'][0]
        tasks.append((S['schengen'], S['schengen_d'].format(w=sd['widthMm'], h=sd['heightMm'], n=n), loc(f'passport-photo/{sd["slug"]}.html', lang), '✈️'))
    for (t, dsc), h, ic in zip(S['everyday'], EVERYDAY_LINKS, EVERYDAY_ICONS):
        if len(tasks) >= 12: break
        tasks.append((t, dsc, loc(h, lang), ic))
    tasks = tasks[:12]
    tlist = ''.join(f'<a class="task" href="{h}"><span class="ti">{ic}</span><b>{e(t)}</b><small>{e(dsc)}</small><span class="go">→</span></a>' for t, dsc, h, ic in tasks)

    rows = ''.join(f'<tr><td><a href="{loc("passport-photo/" + d["slug"] + ".html", lang)}">{e(doc_name(c, d, S, lang))}</a></td><td>{d["widthMm"]}×{d["heightMm"]} mm</td><td>{d["widthPx"]}×{d["heightPx"]} px</td><td>{e(bgname(d, S))}</td></tr>' for d in docs)
    fblock = ''
    if forms:
        items = []
        for f in forms:
            src = f' <a href="{e(f["src"])}" rel="nofollow noopener" target="_blank" style="font-size:14px">{S["source"]}</a>' if f.get('src') else ''
            more = f' · {f["extra"]}' if f.get('extra') else ''
            link = f' <a href="{loc(f["link"], lang)}">{S["open"]}</a>' if f.get('link') else ''
            items.append(f'<li><b>{e(f["title"])}</b>: {e(f["desc"])}{link}{src}{more}</li>')
        fblock = f'<h2 id="forms">{e(S["forms"].format(n=n))}</h2><ul>{"".join(items)}</ul>'

    answer = S['answer'].format(n=n, doc=mdl, w=md['widthMm'], h=md['heightMm'], pw=md['widthPx'], ph=md['heightPx'], bg=bgname(md, S))
    faq = [(S['faq_size'][0].format(n=n, doc=mdl), S['faq_size'][1].format(answer=answer))]
    visa = next((d for d in docs if 'visa' in d['id'] and 'schengen' not in d['id']), None)
    if visa and visa is not md:
        faq.append((S['faq_visa'][0].format(n=n), S['faq_visa'][1].format(w=visa['widthMm'], h=visa['heightMm'], pw=visa['widthPx'], ph=visa['heightPx'], bg=bgname(visa, S))))
    faq += [tuple(f['faq']) for f in forms if f.get('faq')]
    faq += [(S['faq_home'][0].format(n=n), S['faq_home'][1].format(n=n)), (S['faq_shrink'][0].format(n=n), S['faq_shrink'][1]), tuple(S['faq_up'])]
    faqh = ''.join(f'<h3>{e(q)}</h3><p>{e(a)}</p>' for q, a in faq)
    official = f'<p>{S["official"]}: <a href="{e(c["official"])}" rel="nofollow noopener" target="_blank">{e(c["official"])}</a></p>' if c.get('official') else ''

    title = S['title'].format(n=n)
    desc = S['desc'].format(n=n, doc=mdl, w=md['widthMm'], h=md['heightMm'],
                            visa=S['desc_visa'].format(w=visa['widthMm'], h=visa['heightMm']) if visa and visa is not md else '', forms=S['desc_forms'] if forms else '')
    path = f'country/{cid}.html' if lang == 'en' else f'{lang}/country/{cid}.html'
    url = f'{SITE}/{path}'
    siblings = ''
    if lang != 'en':
        sib = [(k, v) for k, v in TARGETS[lang].items() if k != cid]
        if sib: siblings = ' · '.join(f'<a href="{lang}/country/{k}.html">{e(v)}</a>' for k, v in sib) + ' · '
    ld = [{'@context': 'https://schema.org', '@type': 'FAQPage', 'inLanguage': HTML_LANG[lang], 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faq]},
          {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
              {'@type': 'ListItem', 'position': 1, 'name': BRAND, 'item': f'{SITE}/'},
              {'@type': 'ListItem', 'position': 2, 'name': S['all'].rstrip(' →'), 'item': f'{SITE}/country/'},
              {'@type': 'ListItem', 'position': 3, 'name': n, 'item': url}]},
          {'@context': 'https://schema.org', '@type': 'ItemList', 'name': S['top'].format(n=n),
           'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': t, 'url': (url + h) if h.startswith('#') else f'{SITE}/{h.split("#")[0]}'} for i, (t, d_, h, ic_) in enumerate(tasks)]},
          {'@context': 'https://schema.org', '@type': 'WebPage', 'name': title, 'url': url, 'dateModified': '2026-12-12', 'inLanguage': HTML_LANG[lang],
           'about': {'@type': 'Country', 'name': cname(c)}}]
    nav, foot = NAV, FOOT
    if lang in UI_LANGS:
        li = UI_LANGS.index(lang)
        for row in UI_SORTED:
            nav = nav.replace(row[0], row[li + 1]); foot = foot.replace(row[0], row[li + 1])
        nav = nav.replace('<a class="logo" href="index.html">PDF<span>foto</span></a>', f'<a class="logo" href="{lang}/"><img src="favicon.svg" alt="PDFfoto logo" width="30" height="30"><b class="wm">PDF<span>foto</span></b></a>')
    alt = lang_switch(cid, lang)
    base = '../../' if lang != 'en' else '../'
    return path, f'''<!DOCTYPE html>
<html lang="{HTML_LANG[lang]}"{' dir="rtl"' if lang in RTL else ''}>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<base href="{base}">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="manifest" href="manifest.json">
<meta name="theme-color" content="#4f46e5">
<link rel="stylesheet" href="assets/style.css">
<!-- ADSENSE: paste your AdSense <script> here after approval -->
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>
<body>
{nav}
<main>
  <p class="center"><a class="badge" href="country/" style="text-decoration:none">{S["badge"]}</a></p>
  <h1>{flag} {S["h1"].format(n=e(n))}</h1>
  <p class="sub">{e(S["sub"].format(n=n))}</p>
  {alt}
  <p class="answer"><b>{S["qa"]}:</b> {e(answer)} <a href="{loc("passport-photo/" + md["slug"] + ".html", lang)}">{S["make"]}</a></p>
  <h2 style="margin-top:22px">{e(S["top"].format(n=n))}</h2>
  <div class="task-grid">{tlist}</div>
  <div class="ad-slot"><!-- ADSENSE ad unit --> Ad</div>
  <section class="content">
    <h2>{e(S["sizes"].format(n=n))}</h2>
    <table class="spec-table"><tr>{''.join(f"<th>{e(x)}</th>" for x in S["th"])}</tr>{rows}</table>
    {official}
    {fblock}
    <h2>{S["faqh"]}</h2>{faqh}
    <p style="color:var(--muted)">{S["checked"]}</p>
    <h2>{S["other"]}</h2><p>{siblings}<a href="country/">{S["all"]}</a></p>
  </section>
</main>
{foot}
<script type="module">import './assets/common.js';</script>
</body>
</html>
'''


def slot_page(c, s, lang='en', n=None):
    """One ready-made resizer for a researched form upload (e.g. MyKad scan, KTP scan, signature)."""
    S = strings(lang); C = S['card']; n = n or cname(c); cid = c['id']
    path = slot_path(cid, s, lang); url = f'{SITE}/{path}'
    hubp = f'country/{cid}.html' if lang == 'en' else f'{lang}/country/{cid}.html'
    cfg = {'id': f'country-{cid}-{s["file"]}', 'name': s['label'], 'slots': [{k: v for k, v in s.items() if k in ('mode', 'file', 'w', 'h', 'min', 'max', 'flex', 'minW', 'maxW')}]}
    if S.get('js'): cfg['t'] = S['js']
    title = f'{s["label"]} – {n}: {slot_spec(s, C)} | PDFfoto'
    nav, foot = NAV, FOOT
    if lang in UI_LANGS:
        li = UI_LANGS.index(lang)
        for row in UI_SORTED:
            nav = nav.replace(row[0], row[li + 1]); foot = foot.replace(row[0], row[li + 1])
        nav = nav.replace('<a class="logo" href="index.html">PDF<span>foto</span></a>', f'<a class="logo" href="{lang}/"><img src="favicon.svg" alt="PDFfoto logo" width="30" height="30"><b class="wm">PDF<span>foto</span></b></a>')
    ld = [{'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
              {'@type': 'ListItem', 'position': 1, 'name': BRAND, 'item': f'{SITE}/'},
              {'@type': 'ListItem', 'position': 2, 'name': n, 'item': f'{SITE}/{hubp}'},
              {'@type': 'ListItem', 'position': 3, 'name': s['label'], 'item': url}]},
          {'@context': 'https://schema.org', '@type': 'WebApplication', 'name': f'{s["label"]} – {n}', 'url': url, 'inLanguage': HTML_LANG[lang],
           'applicationCategory': 'MultimediaApplication', 'operatingSystem': 'Any (web browser)', 'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'USD'}}]
    return path, f'''<!DOCTYPE html>
<html lang="{HTML_LANG[lang]}"{' dir="rtl"' if lang in RTL else ''}>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<base href="{'../../' if lang != 'en' else '../'}">
<title>{e(title)}</title>
<meta name="description" content="{e(s['label'] + ' – ' + n + ': ' + slot_spec(s, C) + '. ' + s['note'])}">
<link rel="canonical" href="{url}">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="manifest" href="manifest.json">
<meta name="theme-color" content="#4f46e5">
<link rel="stylesheet" href="assets/style.css">
<!-- ADSENSE: paste your AdSense <script> here after approval -->
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>
<body>
{nav}
<main>
  <p class="center"><a class="badge" href="{hubp}" style="text-decoration:none">{c.get("flag", "")} {e(n)}</a></p>
  <h1>{e(s["label"])}</h1>
  <p class="sub">{e(slot_spec(s, C))} · {e(s["note"])}</p>
  <div class="exam-grid" style="max-width:560px;margin:0 auto">{card(0, s, C)}</div>
  <div class="ad-slot"><!-- ADSENSE ad unit --> Ad</div>
  <section class="content"><p><a href="{hubp}">← {e(S["top"].format(n=n))}</a></p></section>
</main>
{foot}
<script type="module">
import {{ initExam }} from './assets/exam.js';
initExam({json.dumps(cfg, ensure_ascii=False)});
</script>
</body>
</html>
'''


(ROOT / 'country').mkdir(exist_ok=True)
groups = {}
for c in COUNTRIES:
    path, page = hub(c)
    (ROOT / path).write_text(page)
    for f in localized_forms(c['id'], 'en'):
        for sl in f.get('slots', []):
            sp, spage = slot_page(c, sl); (ROOT / sp).write_text(spage)
n_loc = 0
byid = {c['id']: c for c in COUNTRIES}
for lang, cs in TARGETS.items():
    for cid, nloc in cs.items():
        path, page = hub(byid[cid], lang, nloc)
        for a, b in GRAMMAR.get(lang, []): page = page.replace(a, b)
        if lang in RTL:   # keep "40×60" and "20–50" in reading order inside right-to-left text
            head, _, body = page.partition('<body>')
            body = re.sub(r'(?<![\w\u2066])(\d+(?:[.,]\d+)?\s?[×–]\s?\d+(?:[.,]\d+)?)(?![\w\u2069])', '\u2066\\1\u2069', body)
            page = head + '<body>' + body
        out = ROOT / path; out.parent.mkdir(parents=True, exist_ok=True); out.write_text(page); n_loc += 1
        groups.setdefault(f'country/{cid}.html', {})[lang] = path
        for f in (localized_forms(cid, lang) if 'card' in LANGS[lang] else []):
            for sl in f.get('slots', []):
                sp, spage = slot_page(byid[cid], sl, lang, nloc)
                for a, b in GRAMMAR.get(lang, []): spage = spage.replace(a, b)
                o = ROOT / sp; o.parent.mkdir(parents=True, exist_ok=True); o.write_text(spage)
                groups.setdefault(slot_path(cid, sl, 'en'), {})[lang] = sp

# hreflang groups for finalize.py
hp = ROOT / 'data/hreflang.json'
h = json.loads(hp.read_text()) if hp.exists() else {}
for en, langs in groups.items():
    h.setdefault(en, {}).update(langs)
hp.write_text(json.dumps(h, ensure_ascii=False, indent=1))

# ---- index
cards = ''.join(f'<a class="cty" href="country/{c["id"]}.html" data-n="{e(cname(c).lower())}"><span class="fl">{c.get("flag", "")}</span>{e(cname(c))}</a>'
                for c in sorted(COUNTRIES, key=cname))
local = ''.join(f'<a href="{lang}/country/{cid}.html" lang="{HTML_LANG[lang]}" hreflang="{HTML_LANG[lang]}">{byid[cid].get("flag", "")} {e(nloc)} <small>{LANG_NATIVE[lang]}</small></a>' for lang, cs in sorted(TARGETS.items(), key=lambda kv: 0) for cid, nloc in sorted(cs.items(), key=lambda kv: cname(byid[kv[0]]))) 
ld = {'@context': 'https://schema.org', '@type': 'ItemList', 'name': 'Popular by Country: photo sizes and online form tools',
      'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': cname(c), 'url': f'{SITE}/country/{c["id"]}.html'} for i, c in enumerate(sorted(COUNTRIES, key=cname))]}
idx = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<base href="../">
<title>Popular by Country – Photo Sizes &amp; Online Form Tools – {len(COUNTRIES)} Countries | PDFfoto</title>
<meta name="description" content="Pick your country for its official passport, visa and ID photo sizes and the photo, signature and PDF tools people use most for online applications. {len(COUNTRIES)} countries, free, nothing uploaded.">
<link rel="canonical" href="{SITE}/country/">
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
  <h1>Popular by Country</h1>
  <p class="sub">Pick your country to see the photo sizes and tools people there use most — every tool opens with that country’s official size and background already set.</p>
  <p class="center"><input id="q" placeholder="Search a country…" style="font-size:17px;padding:10px 14px;border:1px solid var(--line);border-radius:10px;width:min(420px,90%)"></p>
  <div class="cty-grid" id="list">{cards}</div>
  <section class="content"><h2>In your language</h2><div class="pills">{local}</div></section>
</main>
{FOOT}
<script type="module">
import './assets/common.js';
const q = document.getElementById('q');
q.addEventListener('input', () => {{ const v = q.value.trim().toLowerCase(); document.querySelectorAll('.cty').forEach(a => a.hidden = v && !a.dataset.n.includes(v)); }});
</script>
</body>
</html>
'''
(ROOT / 'country/index.html').write_text(idx)

# ---- each photo-size page links back to its country hub
for c in COUNTRIES + ([SCHENGEN] if SCHENGEN else []):
    for d in c['documents']:
        p = ROOT / 'passport-photo' / f'{d["slug"]}.html'
        if not p.exists(): continue
        t = re.sub(r'<!-- hub -->.*?<!-- /hub -->', '', p.read_text(), flags=re.S)
        target = f'country/{c["id"]}.html' if c['id'] != 'schengen' else 'country/'
        label = f'All {cname(c)} photo sizes &amp; online form tools →' if c['id'] != 'schengen' else 'Photo sizes &amp; form tools by country →'
        t = t.replace('<section class="content">', f'<section class="content"><!-- hub --><p><a href="{target}"><b>{label}</b></a></p><!-- /hub -->', 1)
        p.write_text(t)

# ---- India exam pages: breadcrumb under the India hub
for f in ROOT.glob('*-photo-signature-size.html'):
    t = f.read_text()
    t = t.replace('"name": "Form photo & signature resizer", "item": "https://pdffoto.com/form-photo-signature-resizer.html"', '"name": "India", "item": "https://pdffoto.com/country/india.html"')
    t = t.replace('<h2>Other application forms</h2><p><a href="form-photo-signature-resizer.html">All form sizes</a>', '<h2>Other application forms</h2><p><a href="country/india.html">India: all photo sizes &amp; forms</a> · <a href="form-photo-signature-resizer.html">All form sizes</a>')
    f.write_text(t)

# ---- llms.txt
lp = ROOT / 'llms.txt'
t = re.sub(r'\n## Countries\n.*?(?=\n## |\Z)', '', lp.read_text(), flags=re.S)
t += '\n## Countries\n' + f'- [Popular by Country]({SITE}/country/): photo sizes and online form tools for {len(COUNTRIES)} countries\n' + ''.join(
    f'- [{cname(c)}]({SITE}/country/{c["id"]}.html): {cname(c)} passport photo {main_doc(c)["widthMm"]}×{main_doc(c)["heightMm"]} mm, visa and ID photo sizes, online form tools\n' for c in sorted(COUNTRIES, key=cname)) + ''.join(
    f'- [{nloc}]({SITE}/{lang}/country/{cid}.html) ({lang})\n' for lang, cs in TARGETS.items() for cid, nloc in cs.items())
lp.write_text(t)
print('country hubs:', len(COUNTRIES), '+ localized:', n_loc)
