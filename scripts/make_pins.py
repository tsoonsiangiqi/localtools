"""Weekly Pinterest pins.

  python3 scripts/make_pins.py queue          # (re)build pins/queue.json from specs, skipping published pins
  python3 scripts/make_pins.py next [N]       # render the next N (default 10) queued pins into pins/,
                                              # write pins/batch.json  [{file,title,link,desc}]
  python3 scripts/make_pins.py done           # move pins/batch.json entries from queue to pins/published.json

Images are served for Pinterest's "Save from URL" from the preview branch:
  https://rawcdn.githack.com/tsoonsiangiqi/localtools/<commit sha>/pins/<file>
"""
import sys, json, pathlib, re
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import pin_render as R
from country_i18n import TARGETS

ROOT = R.ROOT
QUEUE, PUB, BATCH = ROOT / 'pins/queue.json', ROOT / 'pins/published.json', ROOT / 'pins/batch.json'
SPECS = R.specs

# Local-language passport titles ({n} = country name in that language)
LOCAL_TITLE = {'ms': 'Saiz Gambar Pasport {n}', 'zh': '{n}护照照片尺寸', 'ja': '{n}のパスポート写真サイズ', 'ar': 'مقاس صورة جواز السفر في {n}',
               'es': 'Tamaño de foto para pasaporte en {n}', 'hi': '{n} पासपोर्ट फोटो साइज़', 'fil': 'Sukat ng Passport Photo sa {n}', 'ur': '{n} پاسپورٹ فوٹو سائز',
               'bn': '{n} পাসপোর্ট ছবির সাইজ', 'id': 'Ukuran Pas Foto Paspor {n}', 'de': 'Passbild Größe {n}', 'fr': 'Taille de photo de passeport ({n})'}
DESC = {
 'en': "{t}: {w} × {h} mm ({pw} × {ph} pixels at 300 DPI), {bg} background. Make your photo free online at PDFfoto — the official size and background are set automatically, your photo is never uploaded, and you can download a digital file or a 4×6 print sheet.",
 'hi': "{t}: {w} × {h} mm (300 DPI पर {pw} × {ph} पिक्सेल), बैकग्राउंड: {bg}। PDFfoto पर मुफ़्त में फोटो बनाएं — आधिकारिक साइज़ और बैकग्राउंड अपने-आप सेट, फोटो अपलोड नहीं होती, डिजिटल फ़ाइल या 4×6 प्रिंट शीट डाउनलोड करें।",
 'fil': "{t}: {w} × {h} mm ({pw} × {ph} pixels sa 300 DPI), background: {bg}. Gumawa ng litrato nang libre sa PDFfoto — naka-set na ang opisyal na sukat at background, hindi ina-upload ang litrato, at puwede mong i-download ang digital file o 4×6 print sheet.",
 'ur': "{t}: {w} × {h} ملی میٹر (300 DPI پر {pw} × {ph} پکسل)، بیک گراؤنڈ: {bg}۔ PDFfoto پر مفت فوٹو بنائیں — سرکاری سائز اور بیک گراؤنڈ خود بخود سیٹ، تصویر اپ لوڈ نہیں ہوتی، ڈیجیٹل فائل یا 4×6 پرنٹ شیٹ ڈاؤن لوڈ کریں۔",
 'bn': "{t}: {w} × {h} মিমি (300 DPI-তে {pw} × {ph} পিক্সেল), ব্যাকগ্রাউন্ড: {bg}। PDFfoto-তে বিনামূল্যে ছবি তৈরি করুন — অফিসিয়াল সাইজ ও ব্যাকগ্রাউন্ড স্বয়ংক্রিয়ভাবে সেট, ছবি আপলোড হয় না, ডিজিটাল ফাইল বা 4×6 প্রিন্ট শিট ডাউনলোড করুন।",
 'id': "{t}: {w} × {h} mm ({pw} × {ph} piksel pada 300 DPI), latar: {bg}. Buat pas foto gratis di PDFfoto — ukuran dan warna latar resmi diatur otomatis, foto tidak diunggah, unduh file digital atau lembar cetak 4×6.",
 'ms': "{t}: {w} × {h} mm ({pw} × {ph} piksel pada 300 DPI), latar belakang: {bg}. Buat gambar percuma di PDFfoto — saiz dan latar rasmi ditetapkan secara automatik, gambar tidak dimuat naik, muat turun fail digital atau helaian cetak 4×6.",
 'zh': "{t}：{w} × {h} 毫米（300 DPI 下 {pw} × {ph} 像素），背景：{bg}。在 PDFfoto 免费制作证件照：官方尺寸和背景自动设置，照片不会上传，可下载电子版或 4×6 冲印版。",
 'ja': "{t}：{w} × {h} mm（300 DPIで{pw} × {ph}ピクセル）、背景：{bg}。PDFfotoで証明写真を無料作成：公式サイズと背景色が自動で設定され、写真はアップロードされません。データまたは4×6印刷シートをダウンロードできます。",
 'ar': "{t}: {w} × {h} مم ({pw} × {ph} بكسل بدقة 300 DPI)، الخلفية: {bg}. أنشئ صورتك مجانًا على PDFfoto — يتم ضبط المقاس والخلفية الرسميين تلقائيًا، ولا يتم رفع صورتك، ويمكنك تنزيل ملف رقمي أو ورقة طباعة 4×6.",
 'es': "{t}: {w} × {h} mm ({pw} × {ph} píxeles a 300 DPI), fondo: {bg}. Haz tu foto gratis en PDFfoto: el tamaño y el fondo oficiales se configuran solos, tu foto no se sube y puedes descargar el archivo digital o una hoja de 4×6.",
 'fr': "{t} : {w} × {h} mm ({pw} × {ph} pixels à 300 DPI), fond : {bg}. Faites votre photo gratuitement sur PDFfoto : la taille et le fond officiels sont réglés automatiquement, votre photo n’est jamais envoyée, et vous téléchargez le fichier numérique ou une planche 10×15.",
 'de': "{t}: {w} × {h} mm ({pw} × {ph} Pixel bei 300 DPI), Hintergrund: {bg}. Erstellen Sie Ihr Foto kostenlos bei PDFfoto – Größe und Hintergrund sind automatisch eingestellt, Ihr Foto wird nicht hochgeladen, und Sie erhalten eine digitale Datei oder einen 10×15-Druckbogen.",
}
# most-searched first; everything else follows alphabetically
PRIORITY = ['uae', 'saudi-arabia', 'egypt', 'nigeria', 'kenya', 'ghana', 'south-africa', 'thailand', 'vietnam', 'south-korea', 'turkey', 'italy',
            'netherlands', 'brazil', 'portugal', 'argentina', 'colombia', 'peru', 'chile', 'singapore', 'hong-kong', 'taiwan', 'new-zealand', 'ireland',
            'nepal', 'sri-lanka', 'qatar', 'kuwait', 'morocco', 'russia', 'ukraine', 'poland', 'iran', 'israel', 'switzerland', 'austria', 'belgium']


def load(p, default):
    return json.loads(p.read_text()) if p.exists() else default


def doc_label(c, d):
    n = d['name']
    for pre in (c['name'] + ' ',):
        if n.startswith(pre):
            n = n[len(pre):]
    return n


def entry_file(e):
    return f"{e[1]}-photo-size-{e[2]}.png"


def build_queue():
    pub = set(load(PUB, []))
    order = PRIORITY + sorted(c for c in SPECS if c not in PRIORITY and c != 'schengen')
    q, later = [], []
    for cid in order:
        c = SPECS.get(cid)
        if not c:
            continue
        docs = c['documents']
        pas = next((d for d in docs if 'passport' in d['id']), docs[0])
        n_en = c['name']
        first = [[cid, pas['id'], 'en', f"{n_en} Passport Photo Size" if 'passport' in pas['id'] else f"{n_en} {doc_label(c, pas)} Photo Size",
                  f"country/{cid}.html", None, None]]
        for lang, cs in TARGETS.items():
            if cid in cs and lang in LOCAL_TITLE and lang in R.T:
                first.append([cid, pas['id'], lang, LOCAL_TITLE[lang].format(n=cs[cid]), f"{lang}/country/{cid}.html", None, None])
        q += first
        for d in docs:
            if d['id'] != pas['id']:
                later.append([cid, d['id'], 'en', f"{n_en} {doc_label(c, d)} Photo Size", f"passport-photo/{d['slug']}.html" if d.get('slug') else f"country/{cid}.html", None, None])
    q = [e for e in q + later if entry_file(e) not in pub]
    QUEUE.write_text(json.dumps(q, ensure_ascii=False, indent=0))
    print('queued', len(q))


def render(n):
    from playwright.sync_api import sync_playwright
    q = load(QUEUE, [])[:n]
    out = []
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={'width': 1000, 'height': 1500})
        for cid, docid, L, title, link, big, flag in q:
            c = SPECS[cid]; d = next(x for x in c['documents'] if x['id'] == docid)
            if L not in R.T:
                L = 'en'
            if d['widthMm'] == 51 and d['heightMm'] == 51 and not big:
                big = '2 × 2 in'
            pg.set_content(R.page(title, L, d, flag or c.get('flag', ''), 'pdffoto.com', None, big)); pg.wait_for_timeout(250)
            f = entry_file([cid, docid, L]); pg.screenshot(path=str(R.OUT / f))
            bg = R.T[L]['bgv'].get(d['bgColorLabel'], d['bgColorLabel'])
            desc = DESC[L].format(t=title, w=f"{d['widthMm']:g}", h=f"{d['heightMm']:g}", pw=d['widthPx'], ph=d['heightPx'], bg=bg if L != 'en' else bg.lower())
            out.append({'file': f, 'title': title[:100], 'link': f"https://pdffoto.com/{link}", 'desc': desc[:500]})
        b.close()
    BATCH.write_text(json.dumps(out, ensure_ascii=False, indent=1))
    print('rendered', len(out))


def done():
    batch = load(BATCH, [])
    files = {x['file'] for x in batch}
    pub = load(PUB, []) + sorted(files)
    PUB.write_text(json.dumps(sorted(set(pub)), indent=0))
    QUEUE.write_text(json.dumps([e for e in load(QUEUE, []) if entry_file(e) not in files], ensure_ascii=False, indent=0))
    BATCH.unlink(missing_ok=True)
    print('published total', len(set(pub)))


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'next'
    {'queue': build_queue, 'done': done}.get(cmd, lambda: render(int(sys.argv[2]) if len(sys.argv) > 2 else 10))()
