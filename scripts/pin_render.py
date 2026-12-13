"""Pinterest pin image renderer (1000x1500). Used by make_pins.py."""
import json, html, pathlib
from playwright.sync_api import sync_playwright
ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / 'pins'; OUT.mkdir(exist_ok=True)
specs = {c['id']: c for c in json.load(open(ROOT / 'assets/specs.json'))['countries']}
T = {
 'en': dict(bg='Background', px='pixels at 300 DPI', checks=['Free, no sign-up', 'Your photo is never uploaded', 'Digital file + 4×6 print sheet'], cta='Make yours free', bgv={'White': 'White', 'Red': 'Red', 'Cream': 'Cream or light grey', 'Light grey': 'Light grey'}),
 'hi': dict(bg='बैकग्राउंड', px='पिक्सेल (300 DPI)', checks=['मुफ़्त, साइन-अप नहीं', 'फोटो अपलोड नहीं होती', 'डिजिटल फ़ाइल + 4×6 प्रिंट शीट'], cta='मुफ़्त में बनाएं', bgv={'White': 'सफ़ेद'}),
 'fil': dict(bg='Background', px='pixels sa 300 DPI', checks=['Libre, walang sign-up', 'Hindi ina-upload ang litrato', 'Digital file + 4×6 print sheet'], cta='Gawin nang libre', bgv={'White': 'Puti'}),
 'ur': dict(bg='بیک گراؤنڈ', px='پکسل (300 DPI)', checks=['مفت، سائن اپ کی ضرورت نہیں', 'تصویر اپ لوڈ نہیں ہوتی', 'ڈیجیٹل فائل + 4×6 پرنٹ شیٹ'], cta='مفت بنائیں', bgv={'White': 'سفید'}),
 'bn': dict(bg='ব্যাকগ্রাউন্ড', px='পিক্সেল (300 DPI)', checks=['বিনামূল্যে, সাইন-আপ নেই', 'ছবি আপলোড হয় না', 'ডিজিটাল ফাইল + 4×6 প্রিন্ট শিট'], cta='বিনামূল্যে তৈরি করুন', bgv={'White': 'সাদা'}),
 'id': dict(bg='Latar', px='piksel (300 DPI)', checks=['Gratis, tanpa daftar', 'Foto tidak diunggah', 'Maks. 200 KB, siap diunggah'], cta='Buat gratis', bgv={'Red': 'Merah'}),
 'ms': dict(bg='Latar belakang', px='piksel (300 DPI)', checks=['Percuma, tanpa daftar', 'Gambar tidak dimuat naik', 'Fail digital + helaian cetak 4×6'], cta='Buat percuma', bgv={'White': 'Putih'}),
 'zh': dict(bg='背景', px='像素（300 DPI）', checks=['免费，无需注册', '照片不会上传', '电子版 + 4×6 冲印版'], cta='免费制作', bgv={'White': '白色'}),
 'ja': dict(bg='背景', px='ピクセル（300 DPI）', checks=['無料・登録不要', '写真はアップロードされません', 'データ ＋ 4×6 印刷シート'], cta='無料で作成', bgv={'White': '白'}),
 'ar': dict(bg='الخلفية', px='بكسل (300 DPI)', checks=['مجاني بدون تسجيل', 'لا يتم رفع صورتك', 'ملف رقمي + ورقة طباعة 4×6'], cta='أنشئها مجانًا', bgv={'White': 'أبيض'}),
 'de': dict(bg='Hintergrund', px='Pixel (300 DPI)', checks=['Kostenlos, ohne Anmeldung', 'Ihr Foto wird nicht hochgeladen', 'Digitale Datei + 10×15-Druckbogen'], cta='Jetzt kostenlos erstellen', bgv={'Light grey': 'Hellgrau', 'White': 'Weiß'}),
 'fr': dict(bg='Fond', px='pixels (300 DPI)', checks=['Gratuit, sans inscription', 'Votre photo n’est jamais envoyée', 'Fichier numérique + planche 10×15'], cta='Créer gratuitement', bgv={'Light grey': 'Gris clair', 'White': 'Blanc'}),
 'es': dict(bg='Fondo', px='píxeles (300 DPI)', checks=['Gratis, sin registro', 'Tu foto no se sube', 'Archivo digital + hoja 4×6'], cta='Hazla gratis', bgv={'White': 'Blanco'}),
}
EN_ID_CHECK3 = 'Under 200 KB, ready to upload'
FONT = {'ja': "'Noto Sans CJK JP'", 'zh': "'Noto Sans CJK SC'"}

def frame_svg(w, h, color):
    # photo frame scaled to fit 360x470, head-and-shoulders silhouette, dimension labels
    s = min(330 / w, 420 / h); W, H = w * s, h * s
    x0, y0 = (640 - W) / 2 - 30, 16
    cx = x0 + W / 2
    edge = '#cbd5e1' if color.lower() in ('#ffffff', '#fff') else color
    return f'''<svg viewBox="0 0 640 520" width="640" height="520" style="direction:ltr" xmlns="http://www.w3.org/2000/svg">
<rect x="{x0}" y="{y0}" width="{W}" height="{H}" rx="6" fill="{color}" stroke="{edge}" stroke-width="3"/>
<clipPath id="c"><rect x="{x0}" y="{y0}" width="{W}" height="{H}" rx="6"/></clipPath>
<g clip-path="url(#c)" fill="#64748b">
<ellipse cx="{cx}" cy="{y0 + H*0.40}" rx="{W*0.21}" ry="{H*0.20}"/>
<path d="M{cx - W*0.48} {y0 + H} C{cx - W*0.45} {y0 + H*0.70} {cx - W*0.18} {y0 + H*0.64} {cx} {y0 + H*0.64} C{cx + W*0.18} {y0 + H*0.64} {cx + W*0.45} {y0 + H*0.70} {cx + W*0.48} {y0 + H} Z"/>
</g>
<g stroke="#4f46e5" stroke-width="3" fill="#4f46e5">
<line x1="{x0}" y1="{y0+H+28}" x2="{x0+W}" y2="{y0+H+28}"/><line x1="{x0}" y1="{y0+H+18}" x2="{x0}" y2="{y0+H+38}"/><line x1="{x0+W}" y1="{y0+H+18}" x2="{x0+W}" y2="{y0+H+38}"/>
<line x1="{x0+W+28}" y1="{y0}" x2="{x0+W+28}" y2="{y0+H}"/><line x1="{x0+W+18}" y1="{y0}" x2="{x0+W+38}" y2="{y0}"/><line x1="{x0+W+18}" y1="{y0+H}" x2="{x0+W+38}" y2="{y0+H}"/>
</g>
<text x="{cx}" y="{y0+H+66}" text-anchor="middle" font-size="30" font-weight="700" fill="#312e81" font-family="Inter">{w:g} mm</text>
<text x="{x0+W+48}" y="{y0+H/2+10}" font-size="30" font-weight="700" fill="#312e81" font-family="Inter">{h:g} mm</text>
</svg>'''

def page(title, lang, d, flag, url, check3=None, big=None):
    t = T[lang]; rtl = lang in ('ar', 'ur')
    checks = list(t['checks']);
    if check3: checks[2] = check3
    bgname = t['bgv'].get(d['bgColorLabel'], d['bgColorLabel'])
    ff = FONT.get(lang, "Inter")
    return f'''<!doctype html><html lang="{lang}" dir="{'rtl' if rtl else 'ltr'}"><meta charset="utf-8"><style>
*{{box-sizing:border-box;margin:0}} body{{width:1000px;height:1500px;font-family:{ff},Inter,'Noto Sans CJK SC','DejaVu Sans','FreeSerif','Noto Color Emoji',sans-serif;
background:linear-gradient(160deg,#4f46e5 0%,#7c3aed 55%,#a855f7 100%);color:#0f172a;display:flex;flex-direction:column;align-items:center;padding:56px 60px 50px}}
.flag{{font-size:96px;line-height:1;font-family:'Noto Color Emoji'}} h1{{color:#fff;font-size:{64 if len(title)<30 else 48}px;line-height:1.15;text-align:center;margin:22px 0 32px;font-weight:800;letter-spacing:-.5px}}
.card{{background:#fff;border-radius:40px;width:880px;padding:40px 40px 46px;display:flex;flex-direction:column;align-items:center;box-shadow:0 30px 60px rgba(30,27,75,.35)}}
.big{{font-family:Inter;font-size:112px;font-weight:900;color:#312e81;letter-spacing:-3px;line-height:1;margin-top:6px}}
.px{{font-size:34px;color:#475569;margin-top:14px}} .bg{{font-size:34px;margin-top:10px;color:#475569}} .bg b{{color:#0f172a}}
ul{{list-style:none;padding:0;margin-top:30px;display:flex;flex-direction:column;gap:12px;font-size:32px;color:#1e293b}} li::before{{content:'✓';color:#16a34a;font-weight:900;margin-inline-end:14px}}
.cta{{margin-top:auto;background:#fff;color:#4f46e5;border-radius:999px;padding:24px 50px;font-size:40px;font-weight:800;display:flex;gap:18px;align-items:center}}
.url{{color:#fff;font-family:Inter;font-size:34px;font-weight:700;margin-top:22px;opacity:.95}}
</style><body><div class="flag">{flag}</div><h1>{html.escape(title)}</h1>
<div class="card">{frame_svg(d['widthMm'], d['heightMm'], '#ffffff' if d['bgColorLabel']=='White' else d['bgColor'])}
<div class="big" dir="ltr">{big or f"{d['widthMm']:g} × {d['heightMm']:g} mm"}</div>
<div class="px"><span dir="ltr">{d['widthPx']} × {d['heightPx']}</span> {t['px']}</div>
<div class="bg">{t['bg']}: <b>{bgname}</b></div>
<ul>{''.join(f'<li>{html.escape(c)}</li>' for c in checks)}</ul></div>
<div class="cta">{t['cta']} {'←' if rtl else '→'}</div><div class="url">{url}</div></body></html>'''

