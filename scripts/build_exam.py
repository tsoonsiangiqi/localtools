"""Exam form photo & signature resizer pages (IBPS, SBI, SSC, UPSC, NEET + generic KB-range pages).
Run after build_landing.py and before finalize.py."""
import json, pathlib, re, sys
from html import escape as e
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from build_pages import NAV, FOOT, SITE, BRAND  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
UPDATED = 'December 2026'

PHOTO = dict(label='Photograph', mode='photo', file='photo', btn='Choose photo')
SIGN = dict(label='Signature', mode='sign', file='signature', btn='Choose signature scan')

BANK_SLOTS = [
    dict(PHOTO, w=200, h=230, min=20, max=50, flex=True, minW=150, maxW=400, note='Recent colour passport-style photo, light background, face clearly visible.'),
    dict(SIGN, w=140, h=60, min=10, max=20, flex=True, minW=140, maxW=420, note='Sign on white paper with a black ink pen. Not in capital letters.'),
    dict(label='Left thumb impression', mode='thumb', file='left-thumb', btn='Choose thumb scan', w=240, h=240, min=20, max=50, flex=True, minW=200, maxW=600, note='Left thumb in black or blue ink on white paper.'),
    dict(label='Handwritten declaration', mode='doc', file='declaration', btn='Choose declaration scan', w=800, h=400, min=50, max=100, flex=True, minW=600, maxW=1600, note='Write the declaration text in English on white paper with black ink.'),
]

EXAMS = {
 'form-photo-signature-resizer': dict(
  id='hub', name='Online application form',
  title='Photo & Signature Resizer for Online Application Forms – Exact Pixels and KB, Free | PDFfoto',
  desc='Resize your photo and signature to the exact pixel size and KB range an online application form asks for — jobs, exams, universities and government portals. Crops, cleans and saves a JPG inside the limit. Free, nothing uploaded.',
  h1='Photo & Signature Resizer for Online Forms',
  sub='Most online forms want a photo and signature of an exact size, like 200 × 230 pixels and 20–50 KB. Set the numbers your form asks for and drop your images.',
  slots=[dict(PHOTO, w=200, h=230, min=20, max=50, flex=True, minW=100, maxW=2000, note='Open “Change size” to type the pixels and KB your form asks for.'),
         dict(SIGN, w=140, h=60, min=10, max=20, flex=True, minW=80, maxW=2000, note='Sign on white paper with a black pen, then take a photo or scan.')],
  rules=['Photos are cropped to the shape you set; signatures are trimmed and placed on a clean white background.', 'The JPG is saved at the highest quality that stays inside your KB limit. If it is below the minimum, blank padding is added inside the file so it reaches it.', 'Ready-made sizes for common forms are listed below.'],
  faq=[('How do I resize a photo for an online application form?', 'Open “Change size” on the photo card, type the width, height and KB range from the form instructions, then drop your photo. The JPG downloads at once.'),
       ('Why does the form say my file is too small?', 'Many forms set a minimum such as 10 KB or 20 KB. Clean images compress below that, so the tool adds blank padding inside the JPG file. The picture does not change.'),
       ('Can I use a phone photo?', 'Yes. Stand against a plain light wall in good light. For a signature, sign on white paper and photograph it from straight above.'),
       ('Are my files uploaded?', 'No. Everything happens in your browser.')]),
 'ibps-photo-signature-size': dict(
  id='ibps', name='IBPS PO, Clerk, SO & RRB',
  title='IBPS Photo & Signature Resizer 2026 – 200×230 px 20–50 KB, Signature 140×60 10–20 KB | PDFfoto',
  desc='Resize your photo, signature, left thumb impression and handwritten declaration to the IBPS sizes: photo 200×230 px 20–50 KB, signature 140×60 px 10–20 KB, thumb 240×240 px 20–50 KB, declaration 800×400 px 50–100 KB. Free, no upload.',
  h1='IBPS Photo & Signature Resizer',
  sub='Get your photo, signature, left thumb impression and handwritten declaration to the exact IBPS size and KB range in one go — free, and nothing is uploaded.',
  slots=BANK_SLOTS,
  rules=['Photo: 200 × 230 pixels (preferred), 20–50 KB, JPG.', 'Signature: 140 × 60 pixels (preferred), 10–20 KB, black ink on white paper.', 'Left thumb impression: 240 × 240 pixels (3 × 3 cm at 200 DPI), 20–50 KB, black or blue ink.', 'Handwritten declaration: 800 × 400 pixels (10 × 5 cm at 200 DPI), 50–100 KB, in English.', 'The same sizes are used for IBPS PO, Clerk, SO, RRB PO and Office Assistant, and by many other bank recruitment forms (for example RBI and IPPB).'],
  faq=[('What is the IBPS photo size in KB?', 'The photo must be 20–50 KB, ideally 200 × 230 pixels, in JPG format.'),
       ('What is the IBPS signature size?', '140 × 60 pixels (preferred) and 10–20 KB, signed with a black pen on white paper.'),
       ('My signature comes out below 10 KB. What do I do?', 'Small black-and-white images compress very well, so a clean 140 × 60 signature is often only 3–6 KB. The tool keeps the exact 140 × 60 pixels and adds blank padding inside the JPG file until it reaches 10 KB. The picture itself does not change.'),
       ('What size is the IBPS handwritten declaration?', '800 × 400 pixels (preferred) and 50–100 KB, written in English on white paper.'),
       ('Are my photo and signature uploaded to your server?', 'No. Everything is resized inside your browser.')]),
 'sbi-photo-signature-size': dict(
  id='sbi', name='SBI PO & Clerk',
  title='SBI PO & Clerk Photo and Signature Resizer – 20–50 KB Photo, 10–20 KB Signature | PDFfoto',
  desc='Resize your photo, signature, left thumb impression and handwritten declaration for the SBI PO and SBI Clerk application: photo 200×230 px 20–50 KB, signature 140×60 px 10–20 KB, thumb 240×240 px, declaration 800×400 px. Free, private.',
  h1='SBI Photo & Signature Resizer',
  sub='Make your photo, signature, thumb impression and declaration fit the SBI PO and Clerk application form — exact size and KB range, nothing uploaded.',
  slots=BANK_SLOTS,
  rules=['Photo: 200 × 230 pixels (preferred), 20–50 KB, JPG.', 'Signature: 140 × 60 pixels (preferred), 10–20 KB, black ink.', 'Left thumb impression: 240 × 240 pixels, 20–50 KB.', 'Handwritten declaration: 800 × 400 pixels, 50–100 KB, in English.'],
  faq=[('What is the SBI PO photo size?', '20–50 KB, 200 × 230 pixels preferred, JPG format.'),
       ('What is the SBI Clerk signature size?', '10–20 KB, 140 × 60 pixels preferred.'),
       ('Can I use a phone photo?', 'Yes. Take it against a plain light wall in good light; the tool crops it to the right shape and size.'),
       ('Are my files uploaded?', 'No. Resizing happens in your browser.')]),
 'ssc-photo-signature-size': dict(
  id='ssc', name='SSC CGL, CHSL, MTS & GD',
  title='SSC Signature Resizer 2026 – 10–20 KB Signature for CGL, CHSL, MTS, GD | PDFfoto',
  desc='Resize your signature to the SSC size: JPG, 10–20 KB, about 6 × 2 cm, for SSC CGL, CHSL, MTS, GD and Selection Post. Includes a 20–50 KB photo resizer for SSC forms that still ask for a photo upload. Free, no upload.',
  h1='SSC Signature & Photo Resizer',
  sub='Make your signature 10–20 KB in JPG for the SSC application — trimmed, cleaned to white and sized in seconds. Nothing is uploaded.',
  slots=[dict(SIGN, w=300, h=100, min=10, max=20, flex=True, minW=200, maxW=600, note='About 6.0 × 2.0 cm. Black or blue ink on white paper.'),
         dict(PHOTO, label='Photo (only if your form asks for an upload)', w=210, h=270, min=20, max=50, flex=True, minW=150, maxW=420, note='3.5 × 4.5 cm style. CGL and CHSL take a live photo instead.')],
  rules=['Signature: JPG, 10–20 KB, about 6.0 cm wide × 2.0 cm high.', 'Photo: SSC CGL and CHSL capture your photo live with the camera during the application, so no photo file is needed there.', 'If another SSC form asks you to upload a photo, the usual size is 3.5 × 4.5 cm and 20–50 KB.'],
  faq=[('What is the SSC signature size in KB?', '10–20 KB in JPG format.'),
       ('Do I need to upload a photo for SSC CGL or CHSL?', 'No. The photo is captured live through the camera in the application module. Only the signature is uploaded.'),
       ('Why is my signature rejected as too small?', 'A clean signature compresses to just a few KB. The tool adds blank padding inside the JPG file until it reaches 10 KB, without changing the picture, so the portal accepts it.'),
       ('Are my files uploaded?', 'No. Everything is processed in your browser.')]),
 'upsc-photo-signature-size': dict(
  id='upsc', name='UPSC (CSE, ESE, CDS, NDA and others)',
  title='UPSC Photo & Signature Resizer 2026 – Photo 20–200 KB, Signature 20–100 KB | PDFfoto',
  desc='Resize your photo and signature for the UPSC online application: photo JPG 20–200 KB, signature JPG 20–100 KB with 350–500 px. Saved as photo.jpg and signature.jpg. Free and private — nothing uploaded.',
  h1='UPSC Photo & Signature Resizer',
  sub='Get the UPSC photo (20–200 KB) and signature (20–100 KB) right first time, already named photo.jpg and signature.jpg. Free, nothing uploaded.',
  slots=[dict(PHOTO, w=413, h=531, min=20, max=200, flex=True, minW=350, maxW=1000, note='Recent colour photo, face about three-quarters of the picture.'),
         dict(SIGN, w=450, h=450, min=20, max=100, flex=True, minW=350, maxW=500, note='Sign three times on one white sheet, then scan it as one image.')],
  rules=['Photo: JPG, 20–200 KB, file named “photo”. The face should cover about three-quarters of the picture.', 'Signature: JPG, 20–100 KB, 350–500 pixels, file named “signature”. Sign three times on one white sheet and scan it as a single image.', 'UPSC also captures a live photograph during the application, and it must match the uploaded photo.'],
  faq=[('What is the UPSC photo size in KB?', 'The photo must be a JPG between 20 KB and 200 KB.'),
       ('What is the UPSC signature size?', 'A JPG between 20 KB and 100 KB, about 350–500 pixels, containing your signature three times.'),
       ('Does the file name matter?', 'UPSC asks for the files to be named photo and signature. This tool saves them as photo.jpg and signature.jpg.'),
       ('Are my files uploaded?', 'No. Resizing happens in your browser.')]),
 'neet-photo-signature-size': dict(
  id='neet', name='NEET UG (NTA)',
  title='NEET Photo Size 2026 Resizer – Passport & Postcard Photo 10–200 KB, Signature 4–30 KB | PDFfoto',
  desc='Resize your NEET UG passport size photo and 4×6 postcard photo to 10–200 KB, your signature to 4–30 KB and your thumb impression to 10–200 KB, all in JPG. Free and private — nothing uploaded.',
  h1='NEET Photo & Signature Resizer',
  sub='Passport photo, 4×6 inch postcard photo, signature and thumb impression for the NEET UG form — exact KB range, JPG, nothing uploaded.',
  slots=[dict(PHOTO, label='Passport size photo', file='passport-photo', w=300, h=420, min=10, max=200, flex=True, note='Light background, face and ears clearly visible, no mask.'),
         dict(PHOTO, label='Postcard size photo (4×6 in)', file='postcard-photo', w=400, h=600, min=10, max=200, flex=True, note='The same recent photo, in 4 × 6 inch postcard shape.'),
         dict(SIGN, w=300, h=100, min=4, max=30, flex=True, note='Running handwriting in black ink on white paper, not capitals.'),
         dict(label='Thumb impression', mode='thumb', file='thumb-impression', btn='Choose thumb scan', w=300, h=420, min=10, max=200, flex=True, note='Clear impression on white paper.')],
  rules=['Passport size photo: JPG, 10–200 KB.', 'Postcard size photo: 4 × 6 inches, JPG, 10–200 KB.', 'Signature: JPG, 4–30 KB, black ink on white paper, running handwriting.', 'Left and right hand finger and thumb impressions: JPG, 10–200 KB.'],
  faq=[('What is the NEET photo size in KB?', 'Both the passport size and the postcard size photos must be JPG files between 10 KB and 200 KB.'),
       ('What size is the NEET postcard photo?', '4 × 6 inches (10.16 × 15.24 cm). Check your information bulletin for whether your name and the date must appear below the photo.'),
       ('What is the NEET signature size?', 'A JPG between 4 KB and 30 KB, signed in running handwriting with a black pen.'),
       ('Are my files uploaded?', 'No. Everything is processed in your browser.')]),
 'photo-resize-20kb-50kb': dict(
  id='photo-20-50', name='any form that asks for a 20–50 KB photo', h2='Photo size for online forms (20–50 KB)',
  title='Photo Resize 20 KB to 50 KB – Passport Photo for Online Forms, Free | PDFfoto',
  desc='Resize a photo to between 20 KB and 50 KB (200×230 px by default) for job, exam and government application forms. Change the pixels or KB range if your form differs. Free, no upload.',
  h1='Resize Photo to 20–50 KB',
  sub='The most common size for Indian exam and job application forms: 200 × 230 pixels, 20–50 KB, JPG. Change it below if your form asks for something else.',
  slots=[dict(PHOTO, w=200, h=230, min=20, max=50, flex=True, minW=150, maxW=600, note='Plain light background, face clearly visible.')],
  rules=['Default: 200 × 230 pixels, 20–50 KB, JPG.', 'Open “Change size” on the card to set your form’s exact pixels and KB range.'],
  faq=[('How do I resize a photo between 20 KB and 50 KB?', 'Drop the photo on the card. It is cropped to 200 × 230 pixels and saved as a JPG between 20 and 50 KB.'),
       ('What if my form needs 10–100 KB or 300 × 400 px?', 'Open “Change size” and type the numbers before choosing the photo.'),
       ('Are my photos uploaded?', 'No. Everything happens in your browser.')]),
 'signature-resize-10kb-20kb': dict(
  id='sign-10-20', name='any form that asks for a 10–20 KB signature', h2='Signature size for online forms (10–20 KB)',
  title='Signature Resize 10 KB to 20 KB – 140×60 px Signature for Online Forms, Free | PDFfoto',
  desc='Resize a scanned signature to between 10 KB and 20 KB (140×60 px by default) for exam, bank and government application forms. Trims the paper, whitens the background, JPG. Free, no upload.',
  h1='Resize Signature to 10–20 KB',
  sub='Photograph or scan your signature on white paper — the tool trims it, cleans the background to white and saves a 10–20 KB JPG.',
  slots=[dict(SIGN, w=140, h=60, min=10, max=20, flex=True, minW=140, maxW=500, note='Black ink on white paper works best.')],
  rules=['Default: 140 × 60 pixels (preferred), 10–20 KB, JPG.', 'If a clean signature is below 10 KB, blank padding is added inside the JPG file so it reaches 10 KB. The picture stays exactly the same.', 'Open “Change size” on the card for other sizes.'],
  faq=[('How do I resize my signature to 10–20 KB?', 'Take a clear photo or scan of your signature on white paper and drop it on the card. It is trimmed, cleaned and saved as a 10–20 KB JPG.'),
       ('Can I take the signature photo with my phone?', 'Yes. Sign on plain white paper, take the photo in good light from straight above, and the tool does the rest.'),
       ('Are my files uploaded?', 'No. Everything happens in your browser.')]),
}

EXAMS.update({
 'jee-main-photo-signature-size': dict(
  id='jee', name='JEE Main (NTA)',
  title='JEE Main Photo Size 2026 Resizer – Photo 10–200 KB, Signature 10–100 KB, JPG | PDFfoto',
  desc='Resize your JEE Main 2026 photograph to 3.5×4.5 cm, 10–200 KB and your signature to 3.5×1.5 cm, 10–100 KB, saved as JPG files named Photograph and Signature. Free and private — nothing uploaded.',
  h1='JEE Main Photo & Signature Resizer',
  sub='Photograph and signature for the JEE Main application form — the KB ranges from the NTA information bulletin, JPG, nothing uploaded.',
  slots=[dict(PHOTO, file='Photograph', w=413, h=531, min=10, max=200, flex=True, note='Recent colour photo, white background, at least 80% of the face (with ears) visible, no mask.'),
         dict(SIGN, file='Signature', w=413, h=177, min=10, max=100, flex=True, note='Sign on white paper with a black pen.')],
  rules=['Photograph: JPG, 10–200 KB, about 3.5 × 4.5 cm, file named “Photograph”.', 'Signature: JPG, 10–100 KB, about 3.5 × 1.5 cm, file named “Signature”.', 'Check the latest information bulletin on jeemain.nta.nic.in before you upload.'],
  faq=[('What is the JEE Main photo size in KB?', 'A JPG between 10 KB and 200 KB, about 3.5 × 4.5 cm, with a white background and at least 80% of the face visible.'),
       ('What is the JEE Main signature size?', 'A JPG between 10 KB and 100 KB, about 3.5 × 1.5 cm, signed on white paper.'),
       ('What should the files be named?', 'The bulletin asks for the photo to be named “Photograph” and the signature “Signature” — the files from this page already have those names.'),
       ('Are my files uploaded?', 'No. Everything is processed in your browser.')]),
 'cuet-photo-signature-size': dict(
  id='cuet', name='CUET UG & PG (NTA)',
  title='CUET Photo Size 2026 Resizer – Photo 10–200 KB, Signature 10–50 KB, JPG | PDFfoto',
  desc='Resize your CUET UG 2026 photograph to 10–200 KB and signature to 10–50 KB in JPG for the NTA application form. White background, exact KB range. Free and private — nothing uploaded.',
  h1='CUET Photo & Signature Resizer',
  sub='Photograph and signature for the CUET application form — exact KB range, JPG, nothing uploaded.',
  slots=[dict(PHOTO, w=413, h=531, min=10, max=200, flex=True, note='Recent colour photo, white background, at least 80% of the face (with ears) visible, no mask.'),
         dict(SIGN, w=413, h=177, min=10, max=50, flex=True, note='Sign on white paper with a black pen, not in capital letters.')],
  rules=['Photograph: JPG, 10–200 KB, white background.', 'Signature: JPG, 10–50 KB (CUET UG 2026 bulletin).', 'CUET PG has asked for other signature limits in some years — open “Change size” if your bulletin differs.'],
  faq=[('What is the CUET photo size in KB?', 'A JPG between 10 KB and 200 KB with a white background and at least 80% of the face visible.'),
       ('What is the CUET signature size?', 'For CUET UG 2026, a JPG between 10 KB and 50 KB. Check your own bulletin, as limits have changed between years and between UG and PG.'),
       ('Are my files uploaded?', 'No. Everything is processed in your browser.')]),
 'rrb-ntpc-signature-size': dict(
  id='rrb', name='RRB NTPC, Group D, ALP & Technician',
  title='RRB NTPC Signature Size 2026 Resizer – 30–49 KB JPG, Min 140×60 px | PDFfoto',
  desc='Resize your signature to 30–49 KB JPG (at least 140×60 pixels) for RRB NTPC, Group D, ALP and Technician 2026 forms. The photo is now taken live in the form. Free and private — nothing uploaded.',
  h1='RRB NTPC Signature Resizer',
  sub='Railway (RRB) 2026 forms take your photo live with the camera — the signature still has to be uploaded as a 30–49 KB JPG.',
  slots=[dict(SIGN, w=420, h=180, min=30, max=49, flex=True, minW=140, maxW=800, note='Running handwriting in black ink on white paper, not capital letters.')],
  rules=['Signature: JPG, 30–49 KB, at least 140 × 60 pixels (CEN 06/2026 and 07/2026).', 'Photograph: captured live with your webcam or phone camera during the application — no photo file is uploaded.', 'If a clean signature is below 30 KB, blank padding is added inside the JPG so it reaches the minimum; the picture stays the same.'],
  faq=[('What is the RRB NTPC signature size in KB?', 'A JPG between 30 KB and 49 KB, at least 140 × 60 pixels, in running handwriting on white paper.'),
       ('Do I need to upload a photo for RRB NTPC 2026?', 'No. The 2026 forms capture a live photograph with your camera during the application; only the signature is uploaded.'),
       ('Are my files uploaded?', 'No. Everything is processed in your browser.')]),
})

HI = {'hub': ('ऑनलाइन फॉर्म के लिए फोटो और सिग्नेचर का साइज़ कैसे बदलें?', 'फॉर्म में लिखे पिक्सेल और KB डालें, फिर अपनी फोटो और सिग्नेचर चुनें — सही साइज़ की JPG तुरंत डाउनलोड हो जाती है।'), 'ibps': ('IBPS फोटो और सिग्नेचर का साइज़ कितना होना चाहिए?', 'फोटो 200 × 230 पिक्सेल और 20–50 KB, सिग्नेचर 140 × 60 पिक्सेल और 10–20 KB, दोनों JPG फॉर्मेट में। यह टूल दोनों को सही साइज़ में बदल देता है और कुछ भी अपलोड नहीं होता।'), 'sbi': ('SBI PO और Clerk के लिए फोटो और सिग्नेचर का साइज़ क्या है?', 'फोटो 200 × 230 पिक्सेल और 20–50 KB, सिग्नेचर 140 × 60 पिक्सेल और 10–20 KB, JPG फॉर्मेट में।'), 'ssc': ('SSC सिग्नेचर का साइज़ कितना होना चाहिए?', 'सिग्नेचर JPG फॉर्मेट में 10–20 KB का होना चाहिए, लगभग 6.0 × 2.0 सेमी। SSC CGL और CHSL में फोटो आवेदन के दौरान कैमरे से लाइव ली जाती है।'), 'upsc': ('UPSC फोटो और सिग्नेचर का साइज़ कितना है?', 'फोटो JPG में 20–200 KB और सिग्नेचर JPG में 20–100 KB (350–500 पिक्सेल) का होना चाहिए। सिग्नेचर एक ही सफ़ेद कागज़ पर तीन बार करके एक इमेज में स्कैन करें।'), 'neet': ('NEET फोटो का साइज़ कितना होना चाहिए?', 'पासपोर्ट साइज़ और पोस्टकार्ड साइज़ (4 × 6 इंच) फोटो JPG में 10–200 KB, और सिग्नेचर 4–30 KB का होना चाहिए।'), 'photo-20-50': ('फोटो को 20 से 50 KB में कैसे करें?', 'फोटो इस पेज पर डालें — वह 200 × 230 पिक्सेल में कटकर 20–50 KB की JPG बन जाती है। कुछ भी अपलोड नहीं होता।'), 'jee': ('JEE Main फोटो और सिग्नेचर का साइज़ कितना है?', 'फोटो JPG में 10–200 KB (लगभग 3.5 × 4.5 सेमी, नाम “Photograph”) और सिग्नेचर JPG में 10–100 KB (नाम “Signature”) होना चाहिए।'), 'cuet': ('CUET फोटो और सिग्नेचर का साइज़ कितना है?', 'CUET UG 2026 में फोटो JPG में 10–200 KB और सिग्नेचर JPG में 10–50 KB होना चाहिए, सफ़ेद बैकग्राउंड के साथ।'), 'rrb': ('RRB NTPC सिग्नेचर का साइज़ कितना है?', 'सिग्नेचर JPG में 30–49 KB और कम से कम 140 × 60 पिक्सेल होना चाहिए। 2026 में फोटो आवेदन के दौरान कैमरे से लाइव ली जाती है।'), 'sign-10-20': ('सिग्नेचर को 10 से 20 KB में कैसे करें?', 'सफ़ेद कागज़ पर किए सिग्नेचर की फोटो डालें — टूल किनारे हटाकर बैकग्राउंड सफ़ेद करता है और 10–20 KB की JPG बनाता है।')}

ALL = list(EXAMS)


DOCLINK = {'ibps': 'india-ibps-bank-exam-photo', 'sbi': 'india-ibps-bank-exam-photo', 'upsc': 'india-upsc-application-photo'}


def card(i, s, docslug=None):
    spec = f'{s["w"]}×{s["h"]} px · {s["min"]}–{s["max"]} KB · JPG'
    return f'''<div class="exam-card" data-slot="{i}">
      <h3>{e(s["label"])}</h3><p class="spec">{spec}</p>
      <div class="drop" tabindex="0" role="button"><strong>{e(s["btn"])}</strong><span style="color:var(--muted)">JPG, PNG or HEIC · photo or scan</span></div>
      <input type="file" accept="image/*,.heic,.heif" hidden>
      <div class="st status"></div>
      <div class="res" hidden><img alt="{e(s["label"])} result"><div class="info"></div><button class="btn ghost dl" type="button">Download again</button></div>
      <p class="spec" style="margin-top:10px">{e(s["note"])}{f' <a href="passport-photo/{docslug}.html">Need a white background? Use the photo maker →</a>' if docslug and s["mode"] == "photo" else ''}</p>
      <details><summary>Change size</summary>
        <label>Width <input class="w" type="number" min="1" value="{s["w"]}"></label><label>Height <input class="h" type="number" min="1" value="{s["h"]}"></label> px<br>
        <label>Min <input class="mn" type="number" min="0" value="{s["min"]}"></label><label>Max <input class="mx" type="number" min="1" value="{s["max"]}"></label> KB
      </details>
    </div>'''


def page(slug, X):
    slots = X['slots']
    cfg = {'id': X['id'], 'name': X['h1'], 'slots': [{k: v for k, v in s.items() if k in ('mode', 'file', 'w', 'h', 'min', 'max', 'flex', 'minW', 'maxW')} for s in slots]}
    rows = ''.join(f'<tr><td>{e(s["label"])}</td><td>{s["w"]} × {s["h"]} px</td><td>{s["min"]}–{s["max"]} KB</td><td>JPG</td></tr>' for s in slots)
    rules = ''.join(f'<li>{e(r)}</li>' for r in X['rules'])
    hq, ha = HI[X['id']]
    faq = ''.join(f'<h3>{e(q)}</h3><p>{e(a)}</p>' for q, a in X['faq']) + f'<h3 lang="hi">{e(hq)}</h3><p lang="hi">{e(ha)}</p>'
    others = ' · '.join(f'<a href="{s}.html">{e(EXAMS[s]["h1"])}</a>' for s in ALL if s != slug)
    answer = X['rules'][0] + (' ' + X['rules'][1] if len(X['rules']) > 1 else '')
    ld = [{'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in X['faq'] + [HI[X['id']]]]},
          {'@context': 'https://schema.org', '@type': 'WebApplication', 'name': f'{BRAND} {X["h1"]}', 'url': f'{SITE}/{slug}.html', 'applicationCategory': 'MultimediaApplication',
           'operatingSystem': 'Any (web browser)', 'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'USD'}},
          {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': BRAND, 'item': f'{SITE}/'},
            {'@type': 'ListItem', 'position': 2, 'name': 'Form photo & signature resizer', 'item': f'{SITE}/form-photo-signature-resizer.html'},
            {'@type': 'ListItem', 'position': 3, 'name': X['h1'], 'item': f'{SITE}/{slug}.html'}]},
          {'@context': 'https://schema.org', '@type': 'WebPage', 'name': X['title'], 'url': f'{SITE}/{slug}.html', 'dateModified': '2026-12-12', 'inLanguage': 'en'},
          {'@context': 'https://schema.org', '@type': 'HowTo', 'name': f'How to resize your photo and signature for {X["name"]}',
           'step': [{'@type': 'HowToStep', 'text': t} for t in ('Take a clear photo against a plain light wall, and sign on white paper with a black pen.', 'Drop each image on its card. It is cropped or trimmed to the right pixel size and saved as a JPG inside the KB range.', 'Upload the downloaded files to the application form.')]}]
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(X['title'])}</title>
<meta name="description" content="{e(X['desc'])}">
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
  <p class="center"><span class="badge">🔒 Resized on your device · nothing uploaded</span></p>
  <h1>{e(X['h1'])}</h1>
  <p class="sub">{e(X['sub'])}</p>
  <p class="answer"><b>Quick answer:</b> {e(answer)}</p>
  <div class="exam-grid">{''.join(card(i, s, DOCLINK.get(X['id'])) for i, s in enumerate(slots))}</div>
  <div class="ad-slot"><!-- ADSENSE ad unit --> Ad</div>
  <section class="content">
    <h2>{e(X.get('h2', X['name'] + ' photo and signature size'))}</h2>
    <table class="spec-table"><tr><th>Document</th><th>Pixels</th><th>File size</th><th>Format</th></tr>{rows}</table>
    <ul>{rules}</ul>
    <p style="color:var(--muted)">Sizes checked in {UPDATED}. Rules can change with each notification, so always compare with the official notice before you submit. You can change any size under “Change size” on the cards.</p>
    <h2>How to use it</h2>
    <ol><li>Take a clear photo against a plain light wall, and sign on white paper with a black pen.</li><li>Drop each image on its card. Photos are cropped to the right shape; signatures and thumbs are trimmed and placed on white.</li><li>The JPG downloads at once, inside the required KB range. Upload it to the form.</li></ol>
    <h2>FAQ</h2>{faq}
    <h2>Other application forms</h2><p><a href="form-photo-signature-resizer.html">All form sizes</a> · {others}</p>
    <h2>More photo tools</h2><p><a href="id-photo.html">Passport Photo Maker</a> · <a href="resize-image.html">Resize Image</a> · <a href="compress-image.html">Compress Image</a> · <a href="remove-background.html">Remove Background</a> · <a href="compress-pdf.html">Compress PDF</a></p>
  </section>
</main>
{FOOT}
<script type="module">
import {{ initExam }} from './assets/exam.js';
initExam({json.dumps(cfg)});
</script>
</body>
</html>
'''


for slug, X in EXAMS.items():
    (ROOT / f'{slug}.html').write_text(page(slug, X))

# links from the general image tools
links = '<a href="form-photo-signature-resizer.html">Photo &amp; signature resizer for online forms</a> · ' + ' · '.join(f'<a href="{s}.html">{e(EXAMS[s]["h1"])}</a>' for s in ALL)
for base in ('resize-image.html', 'compress-image.html', 'id-photo.html'):
    bp = ROOT / base
    t = re.sub(r'<!-- exam -->.*?<!-- /exam -->', '', bp.read_text(), flags=re.S)
    t = re.sub(r'(<section class="content">.*?)(</section>)', lambda m: m.group(1) + f'<!-- exam --><h2>Online application forms</h2><p>{links}</p><!-- /exam -->' + m.group(2), t, count=1, flags=re.S)
    bp.write_text(t)

# llms.txt
lp = ROOT / 'llms.txt'
t = re.sub(r'\n## Online form photo and signature\n.*?(?=\n## |\Z)', '', lp.read_text(), flags=re.S)
t += '\n## Online form photo and signature\n' + ''.join(f'- [{X["h1"]}]({SITE}/{s}.html): {X["desc"]}\n' for s, X in EXAMS.items())
lp.write_text(t)
print('exam pages:', len(EXAMS))
