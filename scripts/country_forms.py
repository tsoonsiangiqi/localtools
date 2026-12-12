"""Country-specific online form / upload specs found by research (December 2026), with sources.
`slot` makes the hub page show a ready-to-use resizer card (same engine as the exam pages).
Only portals that accept edited/resized images get a card; portals that ask for an unedited
camera photo (UK, Canada) get information and links instead."""

PHOTO = dict(mode='photo', file='photo', btn='Choose photo')
SIGN = dict(mode='sign', file='signature', btn='Choose signature scan')
DOC = dict(mode='doc', file='document', btn='Choose scan')

FORMS = {
 'india': [
  dict(title='Bank exam photo, signature, thumb & declaration (IBPS, SBI)', desc='Photo 200×230 px 20–50 KB, signature 140×60 px 10–20 KB, thumb 240×240 px, declaration 800×400 px.', link='ibps-photo-signature-size.html'),
  dict(title='SSC signature 10–20 KB', desc='JPG, 10–20 KB, about 6 × 2 cm. CGL and CHSL take the photo live.', link='ssc-photo-signature-size.html'),
  dict(title='UPSC photo & signature', desc='Photo 20–200 KB, signature 20–100 KB, saved as photo.jpg and signature.jpg.', link='upsc-photo-signature-size.html'),
  dict(title='NEET passport & postcard photo', desc='Passport and 4×6 inch postcard photo 10–200 KB, signature 4–30 KB.', link='neet-photo-signature-size.html'),
  dict(title='Photo 20–50 KB and signature 10–20 KB for any form', desc='The most common size on Indian job and exam portals.', link='photo-resize-20kb-50kb.html'),
 ],
 'bangladesh': [
  dict(title='Government job application photo & signature (Teletalk)', desc='Photo 300×300 px, up to 100 KB; signature 300×80 px. JPG.',
       src='https://admissioncuet.ac.bd/faq',
       slots=[dict(PHOTO, label='Job application photo', w=300, h=300, min=0, max=100, flex=True, minW=200, maxW=600, note='Square photo, light background.'),
              dict(SIGN, label='Signature', w=300, h=80, min=0, max=60, flex=True, minW=200, maxW=600, note='Kept under 60 KB, which every portal accepts.')],
       faq=('What is the photo size for Teletalk job applications in Bangladesh?', 'Most government job portals ask for a 300 × 300 pixel JPG photo up to 100 KB and a 300 × 80 pixel signature. Some university portals allow larger files, but these sizes work everywhere.')),
 ],
 'pakistan': [
  dict(title='PPSC online application photo', desc='At least 3.5 × 4.5 cm, white background, JPG no larger than 60 KB.',
       src='https://ppsc.gop.pk/',
       slots=[dict(PHOTO, label='PPSC photo', w=413, h=531, min=0, max=60, flex=True, minW=300, maxW=800, note='Colour photo, white background, clear contrast.')],
       faq=('What photo size does PPSC accept?', 'The Punjab Public Service Commission asks for a recent passport-size photo at least 4.5 cm high and 3.5 cm wide, white background, as a JPG of 60 KB or less.')),
 ],
 'nepal': [
  dict(title='Lok Sewa (PSC) online form photo & signature', desc='Commonly about 300×350 px photo and 300×80 px signature as JPG; limits differ between portals.',
       src='https://loksewatayariapp.com/blog/loksewa-aayog-vacancy-calendar-2082-83-2',
       slots=[dict(PHOTO, label='PSC photo', w=300, h=350, min=10, max=200, flex=True, minW=200, maxW=700, note='White background. Check the KB limit shown on the upload page.'),
              dict(SIGN, label='Signature', w=300, h=80, min=5, max=100, flex=True, minW=200, maxW=600, note='Sign on white paper with a dark pen.')],
       faq=('What size photo does the Lok Sewa online form need?', 'Portals commonly ask for a white-background JPG photo of about 300 × 350 pixels and a 300 × 80 pixel signature. The exact KB limit is shown on each upload page, so you can change it on the card.')),
 ],
 'malaysia': [
  dict(title='SPA job application (MyResume) photo', desc='35 × 50 mm, white background, face about 70% of the photo, JPG or PNG under 1 MB.',
       src='https://ecentral.my/wp-content/uploads/2022/08/PANDUAN_GAMBAR.pdf',
       slots=[dict(PHOTO, label='SPA profile photo (35×50 mm)', w=413, h=591, min=0, max=1000, flex=True, minW=300, maxW=1200, note='White background is required. Use Remove Background first if needed.'),
              dict(DOC, label='MyKad scan', file='mykad', btn='Choose MyKad photo', w=1000, h=630, min=0, max=1000, flex=True, minW=600, maxW=2000, note='Card upright on a white background, filling most of the picture.')],
       faq=('What photo size does SPA9 / MyResume need?', 'The SPA guide asks for a recent 35 × 50 mm photo on a white background, with the face filling about 70% of the photo, uploaded as JPG or PNG under 1 MB.')),
 ],
 'indonesia': [
  dict(title='CPNS / SSCASN pas foto & documents', desc='Pas foto with red background, JPG up to 200 KB; KTP JPG up to 200 KB; diploma PDF up to 800 KB; transcript PDF up to 500 KB.',
       src='https://www.kompas.tv/info-publik/642732/pendaftaran-cpns-2026-syarat-dan-dokumen-yang-bisa-dipersiapkan',
       slots=[dict(PHOTO, label='Pas foto 4×6 (red background)', w=400, h=600, min=0, max=200, flex=True, minW=200, maxW=900, note='Change the background to red first with Remove Background.'),
              dict(DOC, label='KTP scan', file='ktp', btn='Choose KTP photo', w=1000, h=630, min=0, max=200, flex=True, minW=500, maxW=2000, note='JPG up to 200 KB.')],
       extra='<a href="change-background-to-red.html">Red background</a> · <a href="compress-pdf-to-500kb.html">Compress PDF to 500 KB</a>',
       faq=('Berapa ukuran pas foto untuk SSCASN?', 'Pas foto berlatar merah dalam format JPG/JPEG dengan ukuran file maksimal 200 KB. KTP juga JPG maksimal 200 KB, ijazah PDF maksimal 800 KB dan transkrip PDF maksimal 500 KB.')),
 ],
 'philippines': [
  dict(title='Civil Service Exam ID photo', desc='Philippine passport size 4.5 × 3.5 cm, colour, white background, with a handwritten name tag (signature over printed full name).',
       src='https://csc.gov.ph/', link='passport-photo/philippines-passport-photo.html',
       faq=('What ID photo does the Civil Service Exam need?', 'CSC asks for identical colour ID photos in Philippine passport size (4.5 × 3.5 cm) on a white background, taken in the last three months, with a handwritten name tag showing your signature over your printed full name.')),
 ],
 'united-states': [], 'us': [
  dict(title='DS-160 visa application digital photo', desc='Square JPEG, 600×600 to 1200×1200 pixels, 240 KB or less.',
       src='https://travel.state.gov/content/travel/en/us-visas/visa-information-resources/photos/digital-image-requirements.html',
       slots=[dict(PHOTO, label='DS-160 photo', w=600, h=600, min=0, max=240, flex=True, minW=600, maxW=1200, note='White or off-white background, no glasses.')],
       faq=('What size is the DS-160 photo?', 'The US visa application photo must be a square JPEG between 600 × 600 and 1200 × 1200 pixels and no larger than 240 KB.')),
 ],
 'uk': [
  dict(title='Online passport and visa photo', desc='At least 600 × 750 pixels, 50 KB to 10 MB (passport) or 6 MB (visa). The photo must not be altered by software, so take it fresh or get a photo code from a booth.',
       src='https://www.gov.uk/guidance/how-to-take-a-photo-for-a-visa-application-or-permission', link='passport-photo/uk-passport-photo.html',
       faq=('What size is a UK digital passport photo?', 'At least 600 pixels wide and 750 pixels tall, between 50 KB and 10 MB. For visas the limit is 6 MB. GOV.UK asks for a photo that is not altered by software.')),
 ],
 'canada': [
  dict(title='IRCC online photo (citizenship, PR card)', desc='Citizenship: at least 420 × 540 px, about 240 KB, max 4 MB, saved straight from the camera. PR card: 715 × 1000 to 2000 × 2800 px, max 4 MB.',
       src='https://www.canada.ca/en/immigration-refugees-citizenship/services/permanent-residents/card/photos.html', link='passport-photo/canada-passport-photo.html',
       extra='<a href="compress-pdf-to-2mb.html">Compress PDF to 2 MB</a> · <a href="jpg-to-pdf.html">Scan documents to PDF</a>',
       faq=('What digital photo does IRCC accept?', 'For an online citizenship application the photo must be at least 420 × 540 pixels, about 240 KB and no more than 4 MB, saved directly from the camera. The PR card portal takes 715 × 1000 to 2000 × 2800 pixels up to 4 MB.')),
 ],
 'china': [
  dict(title='全国计算机等级考试 (NCRE) photo', desc='JPG, at least 144 × 192 px (W × H), 20–200 KB, colour ID photo.',
       src='https://m.bendibao.com/show996205.html',
       slots=[dict(PHOTO, label='NCRE photo', w=240, h=320, min=20, max=200, flex=True, minW=144, maxW=720, note='Recent colour ID photo, plain background.')],
       faq=('全国计算机等级考试照片要求是什么?', '近期正面免冠彩色证件照，JPG 格式，像素不小于 144×192（宽×高），文件大小 20KB–200KB。')),
  dict(title='国考 (civil service exam) photo', desc='Blue or white background, JPG, at least 295 × 413 px, then processed by the official photo tool.',
       src='https://m.gwy.com/gjgwy/335692.html', link='change-background-to-blue.html',
       faq=('国考报名照片有什么要求?', '本人近期免冠正面电子证件照，蓝底或白底，JPG 格式，宽不低于 295 像素、高不低于 413 像素，上传前须用官方“照片处理工具”处理。')),
 ],
}
FORMS.pop('united-states')
