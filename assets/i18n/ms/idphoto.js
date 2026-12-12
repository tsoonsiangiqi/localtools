// Passport / visa / ID photo maker: country-aware sizes, AI background removal, print sheet.
import { setupDrop, download, baseName, track, saveHistory } from './common.js';

const $ = id => document.getElementById(id);
const DPI = 300, mm2px = v => Math.round(v / 25.4 * DPI);
const COLORS = ['#ffffff', '#f2f2f2', '#dfe3e8', '#438edb', '#d9001b'];
const TZ = {
  'Asia/Singapore': 'SG', 'Asia/Kuala_Lumpur': 'MY', 'Asia/Kuching': 'MY', 'Asia/Jakarta': 'ID', 'Asia/Makassar': 'ID',
  'Asia/Manila': 'PH', 'Asia/Bangkok': 'TH', 'Asia/Ho_Chi_Minh': 'VN', 'Asia/Saigon': 'VN', 'Asia/Shanghai': 'CN',
  'Asia/Hong_Kong': 'HK', 'Asia/Taipei': 'TW', 'Asia/Tokyo': 'JP', 'Asia/Seoul': 'KR', 'Asia/Kolkata': 'IN', 'Asia/Calcutta': 'IN',
  'Asia/Dubai': 'AE', 'Asia/Riyadh': 'SA', 'Asia/Karachi': 'PK', 'Asia/Dhaka': 'BD', 'Asia/Kathmandu': 'NP', 'Asia/Colombo': 'LK',
  'Asia/Yangon': 'MM', 'Asia/Phnom_Penh': 'KH', 'Europe/London': 'GB', 'Europe/Dublin': 'IE', 'Europe/Berlin': 'DE', 'Europe/Paris': 'FR',
  'Europe/Madrid': 'ES', 'Europe/Rome': 'IT', 'Europe/Amsterdam': 'NL', 'Europe/Warsaw': 'PL', 'Europe/Istanbul': 'TR', 'Europe/Moscow': 'RU',
  'Europe/Kyiv': 'UA', 'Europe/Kiev': 'UA', 'Africa/Lagos': 'NG', 'Africa/Johannesburg': 'ZA', 'Africa/Cairo': 'EG', 'Africa/Nairobi': 'KE',
  'America/New_York': 'US', 'America/Chicago': 'US', 'America/Denver': 'US', 'America/Los_Angeles': 'US', 'America/Phoenix': 'US',
  'America/Anchorage': 'US', 'Pacific/Honolulu': 'US', 'America/Toronto': 'CA', 'America/Vancouver': 'CA', 'America/Edmonton': 'CA',
  'America/Mexico_City': 'MX', 'America/Sao_Paulo': 'BR', 'America/Argentina/Buenos_Aires': 'AR', 'America/Bogota': 'CO', 'America/Lima': 'PE',
  'America/Santiago': 'CL', 'Australia/Sydney': 'AU', 'Australia/Melbourne': 'AU', 'Australia/Brisbane': 'AU', 'Australia/Perth': 'AU',
  'Australia/Adelaide': 'AU', 'Pacific/Auckland': 'NZ',
};

// Countries with the most passport-photo demand; the US is the default when we can't detect the visitor's country.
const DEFAULT_COUNTRY = 'us';
const POPULAR = ['us', 'india', 'uk', 'canada', 'australia', 'schengen', 'china', 'philippines', 'saudi-arabia', 'uae', 'malaysia', 'singapore'];
let SPECS = [], country = null, doc = null, color = '#ffffff', cut = null, box = null, srcName = 'photo', lib = null;

function store(k, v) { try { v === undefined ? (v = localStorage.getItem(k)) : localStorage.setItem(k, v); } catch {} return v; }

function detectCountry() {
  const saved = store('idp_country');
  if (saved && SPECS.find(c => c.id === saved)) return saved;
  let iso = '';
  try { iso = TZ[Intl.DateTimeFormat().resolvedOptions().timeZone] || ''; } catch {}
  if (!iso) for (const l of navigator.languages || []) { const m = l.match(/-([A-Z]{2})$/i); if (m) { iso = m[1].toUpperCase(); break; } }
  const c = SPECS.find(c => c.iso === iso);
  return c ? c.id : DEFAULT_COUNTRY;
}

function findDoc(slug) {
  for (const c of SPECS) for (const d of c.documents) if (d.slug === slug || d.id === slug) return [c, d];
  return null;
}

function buildCountrySelect() {
  const sel = $('country');
  const opt = c => `<option value="${c.id}">${c.flag} ${c.name}</option>`;
  const top = POPULAR.map(id => SPECS.find(c => c.id === id)).filter(Boolean);
  sel.innerHTML = `<optgroup label="Paling popular">${top.map(opt).join('')}</optgroup><optgroup label="Semua negara A–Z">${SPECS.map(opt).join('')}</optgroup>`;
  sel.value = country.id;
  sel.onchange = () => { setCountry(sel.value); render(); };
  $('csearch').oninput = () => {
    const q = $('csearch').value.trim().toLowerCase();
    const hit = SPECS.find(c => c.name.toLowerCase().startsWith(q)) || SPECS.find(c => c.name.toLowerCase().includes(q));
    if (q && hit) { sel.value = hit.id; setCountry(hit.id); render(); }
  };
}

function setCountry(id, docSlug) {
  country = SPECS.find(c => c.id === id) || SPECS[0];
  store('idp_country', country.id);
  $('country').value = country.id;
  doc = country.documents.find(d => d.slug === docSlug) || country.documents[0];
  color = doc.bgColor;
  buildDocs(); buildColors(); showInfo();
}

function buildDocs() {
  $('docs').innerHTML = '';
  country.documents.forEach(d => {
    const b = document.createElement('button');
    b.textContent = `${d.name} · ${d.widthMm}×${d.heightMm} mm`;
    b.className = d === doc ? 'on' : '';
    b.onclick = () => { doc = d; color = d.bgColor; buildDocs(); buildColors(); showInfo(); render(); };
    $('docs').appendChild(b);
  });
}

function buildColors() {
  $('colors').innerHTML = '';
  const list = [...new Set([doc.bgColor.toLowerCase(), ...COLORS])];
  list.forEach(c => {
    const d = document.createElement('div');
    d.className = 'swatch' + (c === color.toLowerCase() ? ' on' : ''); d.style.background = c;
    d.title = c === doc.bgColor.toLowerCase() ? 'Official: ' + doc.bgColorLabel : c;
    d.onclick = () => { color = c; buildColors(); render(); };
    $('colors').appendChild(d);
  });
  const pick = document.createElement('input'); pick.type = 'color'; pick.value = color;
  pick.oninput = () => { color = pick.value; render(); };
  $('colors').appendChild(pick);
}

function showInfo() {
  const el = $('specinfo');
  const li = doc.requirements.map(r => `<li>${esc(r)}</li>`).join('');
  el.innerHTML = `<div class="row" style="gap:22px">
      <div><b>Saiz cetak</b><br>${doc.widthMm} × ${doc.heightMm} mm</div>
      <div><b>Saiz digital</b><br>${doc.widthPx} × ${doc.heightPx} px</div>
      <div><b>Latar belakang</b><br>${esc(doc.background)}</div>
      <div><b>Kepala (dagu–ubun)</b><br>≈ ${doc.headMm} mm</div>${doc.maxKB ? `<div><b>File size</b><br>${doc.minKB ? doc.minKB + '–' : 'up to '}${doc.maxKB} KB JPG</div>` : ''}</div>
    <ul style="margin:10px 0 0;padding-left:20px">${li}</ul>
    ${country.official ? `<p style="margin:8px 0 0">Peraturan rasmi: <a href="${country.official}" target="_blank" rel="noopener">${new URL(country.official).host}</a></p>` : ''}`;
}
// Forms with a KB limit: highest JPEG quality under the maximum; blank COM padding up to the minimum.
async function fitKB(c, minKB, maxKB) {
  const enc = q => new Promise(r => c.toBlob(r, 'image/jpeg', q));
  let b = await enc(0.95);
  if (b.size > maxKB * 1024) {
    let lo = 0.1, hi = 0.95, best = null;
    for (let i = 0; i < 9; i++) { const q = (lo + hi) / 2, t = await enc(q); if (t.size <= maxKB * 1024) { best = t; lo = q; } else hi = q; }
    b = best || await enc(0.1);
  }
  const need = minKB * 1024 + 512 - b.size;
  if (minKB && need > 0) {
    const src = new Uint8Array(await b.arrayBuffer()), parts = [src.slice(0, 2)];
    for (let left = need; left > 0;) { const n = Math.min(65533, Math.max(4, left - 4)), seg = new Uint8Array(n + 4); seg[0] = 0xFF; seg[1] = 0xFE; seg[2] = (n + 2) >> 8; seg[3] = (n + 2) & 255; seg.fill(0x20, 4); parts.push(seg); left -= n + 4; }
    parts.push(src.slice(2)); b = new Blob(parts, { type: 'image/jpeg' });
  }
  return b;
}
const esc = s => String(s).replace(/[&<>"']/g, m => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[m]));

// Subject box + head width/centre from alpha channel.
function analyse(bmp) {
  const s = Math.min(1, 400 / Math.max(bmp.width, bmp.height));
  const w = Math.round(bmp.width * s), h = Math.round(bmp.height * s);
  const c = new OffscreenCanvas(w, h), x = c.getContext('2d');
  x.drawImage(bmp, 0, 0, w, h);
  const a = x.getImageData(0, 0, w, h).data;
  let top = h, bottom = 0;
  for (let y = 0; y < h; y++) for (let i = 0; i < w; i++) if (a[(y * w + i) * 4 + 3] > 128) { if (y < top) top = y; if (y > bottom) bottom = y; }
  let best = 0, cx = w / 2;
  const y0 = top + Math.round((bottom - top) * 0.06), y1 = top + Math.round((bottom - top) * 0.28);
  for (let y = y0; y <= y1; y++) {
    let l = -1, r = -1;
    for (let i = 0; i < w; i++) if (a[(y * w + i) * 4 + 3] > 128) { if (l < 0) l = i; r = i; }
    if (l >= 0 && r - l > best) { best = r - l; cx = (l + r) / 2; }
  }
  return { top: top / s, headW: Math.max(best, 1) / s, headCx: cx / s };
}

// Draw the photo at a given pixel size, framing by the document's head height.
function compose(W, H) {
  const c = document.createElement('canvas'); c.width = W; c.height = H;
  const x = c.getContext('2d');
  x.fillStyle = color; x.fillRect(0, 0, W, H);
  if (!cut) return c;
  const pxPerMm = H / doc.heightMm;
  const headPx = doc.headMm * pxPerMm;
  const crownPx = Math.max(2, (doc.heightMm - doc.headMm) * 0.36) * pxPerMm;
  const scale = headPx / (box.headW * 1.35) * (+$('zoom').value / 100);
  const ox = W / 2 - box.headCx * scale + (+$('dx').value / 100) * W;
  const oy = crownPx - box.top * scale + (+$('dy').value / 100) * H;
  x.imageSmoothingQuality = 'high';
  x.drawImage(cut, ox, oy, cut.width * scale, cut.height * scale);
  return c;
}

function render() {
  const digital = compose(doc.widthPx, doc.heightPx);
  const pv = $('photo'); pv.width = digital.width; pv.height = digital.height; pv.getContext('2d').drawImage(digital, 0, 0);
  // Guide lines for head height (only on preview).
  if (cut && $('guides').checked) {
    const x = pv.getContext('2d'), pxPerMm = pv.height / doc.heightMm;
    const top = Math.max(2, (doc.heightMm - doc.headMm) * 0.36) * pxPerMm, bot = top + doc.headMm * pxPerMm;
    x.strokeStyle = 'rgba(79,70,229,.8)'; x.setLineDash([6, 5]); x.lineWidth = Math.max(1, pv.width / 300);
    [top, bot].forEach(y => { x.beginPath(); x.moveTo(0, y); x.lineTo(pv.width, y); x.stroke(); });
  }
  $('cap').textContent = `${country.flag} ${doc.name} · ${doc.widthPx}×${doc.heightPx} px`;
  // 4x6 inch print sheet at physical size.
  const P = compose(mm2px(doc.widthMm), mm2px(doc.heightMm));
  const SW = 6 * DPI, SH = 4 * DPI, gap = mm2px(2);
  const sh = $('sheet'); sh.width = SW; sh.height = SH;
  const x = sh.getContext('2d'); x.fillStyle = '#fff'; x.fillRect(0, 0, SW, SH);
  const cols = Math.max(1, Math.floor((SW - gap) / (P.width + gap))), rows = Math.max(1, Math.floor((SH - gap) / (P.height + gap)));
  const offX = (SW - cols * (P.width + gap) + gap) / 2, offY = (SH - rows * (P.height + gap) + gap) / 2;
  x.strokeStyle = '#bbb';
  for (let r = 0; r < rows; r++) for (let k = 0; k < cols; k++) {
    const px = offX + k * (P.width + gap), py = offY + r * (P.height + gap);
    x.drawImage(P, px, py); x.strokeRect(px - .5, py - .5, P.width + 1, P.height + 1);
  }
  $('sheetcap').textContent = `Helaian cetak 4×6 inci · ${cols * rows} keping · cetak di mana-mana kiosk foto`;
}

async function hasAlpha(file) {
  const b = await createImageBitmap(file);
  const c = new OffscreenCanvas(64, 64), x = c.getContext('2d'); x.drawImage(b, 0, 0, 64, 64);
  const d = x.getImageData(0, 0, 64, 64).data;
  for (let i = 3; i < d.length; i += 4) if (d[i] < 250) return true;
  return false;
}

async function run(file) {
  if (!file.type.startsWith('image/')) return alert('Sila pilih imej.');
  srcName = baseName(file.name);
  $('work').hidden = false; cut = null; render();
  $('status').textContent = 'Menyediakan…'; $('bar').style.width = '5%';
  try {
    let blob = file;
    if (file.type !== 'image/png' || !(await hasAlpha(file))) {
      $('status').textContent = 'Memuatkan model AI…';
      if (!lib) lib = await import('https://cdn.jsdelivr.net/npm/@imgly/background-removal@1.7.0/+esm');
      blob = await (lib.removeBackground || lib.default)(file, { progress: (k, c, t) => { if (t) { const p = Math.round(c / t * 100); $('bar').style.width = p + '%'; $('status').textContent = 'Memuat turun model AI (kali pertama sahaja)… ' + p + '%'; } } });
    }
    cut = await createImageBitmap(blob); box = analyse(cut);
    $('bar').style.width = '100%';
    $('status').innerHTML = '<span class="ok">Siap.</span> Semak garis putus-putus: atas kepala pada garis atas, dagu pada garis bawah. Guna Zum / Atas-bawah untuk melaras.';
    render(); track('idphoto', { country: country.id, document: doc.slug });
    $('work').scrollIntoView({ behavior: 'smooth', block: 'start' });
  } catch (e) { console.error(e); $('status').textContent = 'Ralat: ' + e.message; }
}

export async function initIdPhoto(preset) {
  SPECS = (await (await fetch(new URL('../../specs.json', import.meta.url))).json()).countries;
  const hit = preset && findDoc(preset) || (location.hash && findDoc(location.hash.slice(1)));
  country = SPECS.find(c => c.id === (hit ? hit[0].id : detectCountry())) || SPECS[0];
  buildCountrySelect();
  setCountry(country.id, hit && hit[1].slug);
  ['zoom', 'dx', 'dy', 'guides'].forEach(id => $(id).addEventListener('input', render));
  $('reset').onclick = () => { $('zoom').value = 100; $('dx').value = 0; $('dy').value = 0; render(); };
  const save = async (canvas, suffix, kb) => {
    let b = await new Promise(r => canvas.toBlob(r, 'image/jpeg', 0.95));
    if (kb && doc.maxKB) b = await fitKB(canvas, doc.minKB || 0, doc.maxKB);
    const n = `${srcName}-${doc.slug}-${suffix}.jpg`; download(b, n); saveHistory(b, n, 'ID photo');
  };
  $('dl1').onclick = () => { if (!cut) return; window.pfTrack?.('idphoto_download', { country: country.id, document: doc.slug, kind: 'digital' }); save(compose(doc.widthPx, doc.heightPx), 'digital', true); };
  $('dl2').onclick = () => { if (!cut) return; window.pfTrack?.('idphoto_download', { country: country.id, document: doc.slug, kind: 'print_sheet' }); save($('sheet'), 'print-4x6'); };
  setupDrop($('drop'), $('file'), f => run(f[0]));
  render();
}
