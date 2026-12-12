"""Build assets/specs.json from the upstream MIT dataset + our verified overrides.
Upstream: https://github.com/BlondDev-Art/passport-photo-specs (MIT, (c) 2026 IDPhotoSnap)
"""
import json, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
up = json.loads((root / 'data/specs-upstream.json').read_text())

# Verified corrections (official source URL kept with each).
OVERRIDES = {
    # ICA: "Your photograph must be 400 x 514 pixels when you upload it via our e-Services."
    'singapore': {'widthPx': 400, 'heightPx': 514, 'source': 'https://www.ica.gov.sg/photo-guidelines'},
}
OFFICIAL = {
    'us': 'https://travel.state.gov/content/travel/en/passports/how-apply/photos.html',
    'uk': 'https://www.gov.uk/photos-for-passports',
    'canada': 'https://www.canada.ca/en/immigration-refugees-citizenship/services/canadian-passports/photos.html',
    'australia': 'https://www.passports.gov.au/',
    'singapore': 'https://www.ica.gov.sg/photo-guidelines',
    'india': 'https://www.passportindia.gov.in/',
    'malaysia': 'https://www.imi.gov.my/',
    'schengen': 'https://home-affairs.ec.europa.eu/policies/schengen-borders-and-visa/visa-policy_en',
    'china': 'https://cs.mfa.gov.cn/',
    'japan': 'https://www.mofa.go.jp/',
    'philippines': 'https://consular.dfa.gov.ph/',
    'indonesia': 'https://www.imigrasi.go.id/',
    'thailand': 'https://www.consular.mfa.go.th/',
    'vietnam': 'https://xuatnhapcanh.gov.vn/',
    'hong-kong': 'https://www.immd.gov.hk/',
    'new-zealand': 'https://www.passports.govt.nz/',
    'ireland': 'https://www.ireland.ie/en/dfa/passports/',
    'germany': 'https://www.auswaertiges-amt.de/',
}

# Target head height (chin to crown, mm) by photo format; else 72% of height.
HEAD = {(35,45):34, (51,51):30, (50,70):33.5, (33,48):30.5, (35,50):34, (40,50):34,
        (40,60):36, (30,40):27, (25,35):24, (43,55):36, (35,40):30, (50,50):30}

def iso(flag):
    cps = [ord(ch) - 0x1F1E6 for ch in flag if 0x1F1E6 <= ord(ch) <= 0x1F1FF]
    return ''.join(chr(65 + c) for c in cps) if len(cps) == 2 else ''

import re
HEAD_RE = re.compile(r'(?:head|chin to (?:crown|top)|face)[^.\d]{0,40}?(\d+(?:\.\d+)?)\s*(?:-|–|to)\s*(\d+(?:\.\d+)?)\s*mm', re.I)
def official_head(d):
    m = HEAD_RE.search(' | '.join(d['requirements']))
    if m:
        a, b = float(m.group(1)), float(m.group(2))
        if 15 <= a <= 45 and 15 <= b <= 45 and b < d['heightMm']:
            return round((a + b) / 2, 1)
    return None


# Form / exam photos found by research (Dec 2026). Same photo maker, preset size, background and KB limit.
def _px(mm): return round(mm / 25.4 * 300)
def _doc(cid, slug, name, wmm, hmm, bg, bgl, bgtxt, reqs, wpx=None, hpx=None, mn=0, mx=0, src=''):
    d = {'id': slug.replace('-photo', ''), 'name': name, 'slug': slug, 'widthMm': wmm, 'heightMm': hmm,
         'widthPx': wpx or _px(wmm), 'heightPx': hpx or _px(hmm), 'bgColor': bg, 'bgColorLabel': bgl, 'background': bgtxt, 'requirements': reqs}
    if mx: d['maxKB'] = mx
    if mn: d['minKB'] = mn
    if src: d['source'] = src
    return cid, d
W, R, B = '#ffffff', '#cc0000', '#438edb'
EXTRA = [
 _doc('malaysia', 'malaysia-spa-job-application-photo', 'SPA Job Application (MyResume)', 35, 50, W, 'White', 'Plain white',
      ['Size: 35×50 mm', 'Plain white background (required)', 'Face fills about 70% of the photo', 'Recent photo', 'JPG or PNG under 1 MB'], mx=1000, src='https://ecentral.my/wp-content/uploads/2022/08/PANDUAN_GAMBAR.pdf'),
 _doc('indonesia', 'indonesia-cpns-sscasn-pas-foto', 'CPNS / SSCASN Pas Foto 4×6', 40, 60, R, 'Red', 'Plain red (unless the formation announcement says otherwise)',
      ['Size: 4×6 cm', 'Plain red background', 'Formal clothes', 'JPG/JPEG, maximum 200 KB'], mx=200, src='https://www.kompas.tv/info-publik/642732/pendaftaran-cpns-2026-syarat-dan-dokumen-yang-bisa-dipersiapkan'),
 _doc('pakistan', 'pakistan-ppsc-application-photo', 'PPSC Online Application', 35, 45, W, 'White', 'Plain white',
      ['At least 3.5 cm wide × 4.5 cm high', 'Colour photo, white background, clear contrast', 'JPG, no more than 60 KB'], mx=60, src='https://ppsc.gop.pk/'),
 _doc('bangladesh', 'bangladesh-job-application-photo', 'Government Job Application (Teletalk)', 25.4, 25.4, W, 'White', 'White or light',
      ['300 × 300 pixels', 'White or light background', 'JPG, up to 100 KB'], wpx=300, hpx=300, mx=100, src='https://admissioncuet.ac.bd/faq'),
 _doc('nepal', 'nepal-lok-sewa-psc-photo', 'Lok Sewa (PSC) Online Form', 25.4, 29.6, W, 'White', 'Plain white',
      ['About 300 × 350 pixels', 'White background', 'JPG; check the KB limit on the upload page'], wpx=300, hpx=350, mn=10, mx=200),
 _doc('china', 'china-ncre-exam-photo', 'NCRE Computer Exam (全国计算机等级考试)', 33, 48, W, 'White', 'Plain light',
      ['Imaging area at least 33×48 mm, at least 144×192 px', 'Recent colour ID photo', 'JPG, 20–200 KB'], mn=20, mx=200, src='https://m.bendibao.com/show996205.html'),
 _doc('china', 'china-civil-service-exam-photo', 'Civil Service Exam (国考)', 25, 35, B, 'Blue', 'Blue or white',
      ['Blue or white background', 'JPG, at least 295 × 413 px', 'Process it with the official photo tool before uploading'], src='https://m.gwy.com/gjgwy/335692.html'),
 _doc('india', 'india-ibps-bank-exam-photo', 'IBPS / SBI Bank Exam', 35, 40, W, 'White', 'White or light',
      ['200 × 230 pixels (preferred)', 'Light background, face clearly visible', 'JPG, 20–50 KB'], wpx=200, hpx=230, mn=20, mx=50),
 _doc('india', 'india-upsc-application-photo', 'UPSC Application', 35, 45, W, 'White', 'Plain white',
      ['JPG, 20–200 KB', 'Face about three-quarters of the photo', 'Save it as photo.jpg'], mn=20, mx=200),
 _doc('philippines', 'philippines-civil-service-exam-photo', 'Civil Service Exam ID', 35, 45, W, 'White', 'Plain white',
      ['Philippine passport size 4.5 × 3.5 cm', 'Colour, white background, taken in the last 3 months', 'Handwritten name tag: signature over printed full name'], src='https://csc.gov.ph/'),
]
KB_OVERRIDES = {'us-visa-photo': {'maxKB': 240}}   # travel.state.gov digital image requirements

out = []
for c in up['countries']:
    ov = OVERRIDES.get(c['id'], {})
    docs = []
    for d in c['documents']:
        w, h = d['widthMm'], d['heightMm']
        doc = {k: d[k] for k in ('id', 'name', 'slug', 'widthMm', 'heightMm', 'widthPx', 'heightPx', 'bgColor', 'bgColorLabel', 'background', 'requirements')}
        doc['headMm'] = HEAD.get((round(w), round(h)), round(h * 0.72, 1))
        for k in ('widthPx', 'heightPx'):
            if k in ov: doc[k] = ov[k]
        doc.update(KB_OVERRIDES.get(doc['slug'], {}))
        docs.append(doc)
    # Official head-height ranges stated in the requirements win; share them with same-size documents of the country.
    for d0, doc in zip(c['documents'], docs):
        h = official_head(d0)
        if h:
            for other in docs:
                if (other['widthMm'], other['heightMm']) == (doc['widthMm'], doc['heightMm']):
                    other['headMm'] = h
    for cid, d in EXTRA:
        if cid == c['id']:
            d = dict(d); d['headMm'] = HEAD.get((round(d['widthMm']), round(d['heightMm'])), round(d['heightMm'] * 0.72, 1)); docs.append(d)
    out.append({'id': c['id'], 'name': c['name'], 'flag': c['flag'], 'iso': iso(c['flag']),
                'official': ov.get('source') or OFFICIAL.get(c['id'], ''), 'documents': docs})
out.sort(key=lambda c: c['name'])
meta = {'source': 'passport-photo-specs ' + up['meta']['version'] + ' (MIT, (c) 2026 IDPhotoSnap) + PDFfoto corrections',
        'upstreamUpdated': up['meta']['lastUpdated'], 'countries': len(out), 'documents': sum(len(c['documents']) for c in out)}
(root / 'assets/specs.json').write_text(json.dumps({'meta': meta, 'countries': out}, ensure_ascii=False, separators=(',', ':')))
print(meta)
missing = [c['id'] for c in out if not c['iso']]
print('no iso:', missing)
