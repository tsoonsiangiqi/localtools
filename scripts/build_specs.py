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
        docs.append(doc)
    # Official head-height ranges stated in the requirements win; share them with same-size documents of the country.
    for d0, doc in zip(c['documents'], docs):
        h = official_head(d0)
        if h:
            for other in docs:
                if (other['widthMm'], other['heightMm']) == (doc['widthMm'], doc['heightMm']):
                    other['headMm'] = h
    out.append({'id': c['id'], 'name': c['name'], 'flag': c['flag'], 'iso': iso(c['flag']),
                'official': ov.get('source') or OFFICIAL.get(c['id'], ''), 'documents': docs})
out.sort(key=lambda c: c['name'])
meta = {'source': 'passport-photo-specs ' + up['meta']['version'] + ' (MIT, (c) 2026 IDPhotoSnap) + PDFfoto corrections',
        'upstreamUpdated': up['meta']['lastUpdated'], 'countries': len(out), 'documents': sum(len(c['documents']) for c in out)}
(root / 'assets/specs.json').write_text(json.dumps({'meta': meta, 'countries': out}, ensure_ascii=False, separators=(',', ':')))
print(meta)
missing = [c['id'] for c in out if not c['iso']]
print('no iso:', missing)
