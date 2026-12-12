// Image converter: any common image format in, many formats out. Runs fully in the browser.
import { setupDrop, download, fmtSize, baseName, track, saveHistory } from './common.js';

const $ = id => document.getElementById(id);
const HEIC_LIB = 'https://cdn.jsdelivr.net/npm/heic-to@1.6.7/dist/heic-to.js';      // LGPL-3.0 (libheif)
const TIFF_LIB = 'https://cdn.jsdelivr.net/npm/utif@3.1.0/UTIF.js';                  // MIT
const PDF_LIB = 'assets/vendor/pdf-lib.min.js';                                      // MIT

export const OUTPUTS = {
  jpg: { label: 'JPG', mime: 'image/jpeg', lossy: true },
  png: { label: 'PNG', mime: 'image/png' },
  webp: { label: 'WebP', mime: 'image/webp', lossy: true },
  avif: { label: 'AVIF', mime: 'image/avif', lossy: true },
  gif: { label: 'GIF', mime: 'image/gif' },
  bmp: { label: 'BMP', mime: 'image/bmp' },
  tiff: { label: 'TIFF', mime: 'image/tiff' },
  ico: { label: 'ICO', mime: 'image/x-icon' },
  pdf: { label: 'PDF', mime: 'application/pdf' },
};

// ---------- loaders ----------
const scripts = {};
function loadScript(src, globalName) {
  if (window[globalName]) return Promise.resolve(window[globalName]);
  return scripts[src] ||= new Promise((res, rej) => {
    const s = document.createElement('script'); s.src = src;
    s.onload = () => res(window[globalName]); s.onerror = () => rej(new Error('Could not load ' + src));
    document.head.appendChild(s);
  });
}
let heic = null;
const getHeic = async () => heic ||= await import(HEIC_LIB);

function ext(file) { return (file.name.split('.').pop() || '').toLowerCase(); }
function isHeicFile(f) { return /^image\/hei[cf]/.test(f.type) || ['heic', 'heif', 'hif'].includes(ext(f)); }
function isTiffFile(f) { return f.type === 'image/tiff' || ['tif', 'tiff'].includes(ext(f)); }

// Decode any supported file to a canvas.
export async function decode(file) {
  let bmp;
  if (isHeicFile(file)) {
    const { heicTo } = await getHeic();
    const png = await heicTo({ blob: file, type: 'image/png' });
    bmp = await createImageBitmap(png);
  } else if (isTiffFile(file)) {
    const UTIF = await loadScript(TIFF_LIB, 'UTIF');
    const buf = await file.arrayBuffer();
    const ifds = UTIF.decode(buf);
    UTIF.decodeImage(buf, ifds[0]);
    const rgba = UTIF.toRGBA8(ifds[0]);
    const c = document.createElement('canvas'); c.width = ifds[0].width; c.height = ifds[0].height;
    c.getContext('2d').putImageData(new ImageData(new Uint8ClampedArray(rgba.buffer), c.width, c.height), 0, 0);
    return c;
  } else if (file.type === 'image/svg+xml' || ext(file) === 'svg') {
    const url = URL.createObjectURL(file);
    const img = new Image(); img.src = url; await img.decode();
    const scale = Math.max(1, 1024 / Math.max(img.naturalWidth || 1024, img.naturalHeight || 1024));
    const c = document.createElement('canvas');
    c.width = Math.round((img.naturalWidth || 1024) * scale); c.height = Math.round((img.naturalHeight || 1024) * scale);
    c.getContext('2d').drawImage(img, 0, 0, c.width, c.height); URL.revokeObjectURL(url);
    return c;
  } else {
    try { bmp = await createImageBitmap(file); }
    catch { const url = URL.createObjectURL(file); const img = new Image(); img.src = url; await img.decode(); bmp = img; }
  }
  const c = document.createElement('canvas'); c.width = bmp.width; c.height = bmp.height;
  c.getContext('2d').drawImage(bmp, 0, 0);
  return c;
}

function resize(src, maxW) {
  if (!maxW || src.width <= maxW) return src;
  const c = document.createElement('canvas'); c.width = maxW; c.height = Math.round(src.height * maxW / src.width);
  const x = c.getContext('2d'); x.imageSmoothingQuality = 'high'; x.drawImage(src, 0, 0, c.width, c.height);
  return c;
}

function flatten(src, bg = '#ffffff') {
  const c = document.createElement('canvas'); c.width = src.width; c.height = src.height;
  const x = c.getContext('2d'); x.fillStyle = bg; x.fillRect(0, 0, c.width, c.height); x.drawImage(src, 0, 0);
  return c;
}

const toBlob = (c, mime, q) => new Promise((res, rej) => c.toBlob(b => b ? res(b) : rej(new Error(mime + ' not supported by this browser')), mime, q));

// ---------- encoders not built into browsers ----------
function encodeBMP(c) {
  const w = c.width, h = c.height, d = c.getContext('2d').getImageData(0, 0, w, h).data;
  const row = w * 4, size = 122 + row * h, buf = new ArrayBuffer(size), v = new DataView(buf);
  v.setUint16(0, 0x424d); v.setUint32(2, size, true); v.setUint32(10, 122, true);
  v.setUint32(14, 108, true); v.setInt32(18, w, true); v.setInt32(22, -h, true); v.setUint16(26, 1, true); v.setUint16(28, 32, true);
  v.setUint32(30, 3, true); v.setUint32(34, row * h, true); v.setInt32(38, 2835, true); v.setInt32(42, 2835, true);
  v.setUint32(54, 0x00ff0000, true); v.setUint32(58, 0x0000ff00, true); v.setUint32(62, 0x000000ff, true); v.setUint32(66, 0xff000000, true);
  v.setUint32(70, 0x73524742, true); // 'sRGB'
  const out = new Uint8Array(buf, 122);
  for (let i = 0; i < d.length; i += 4) { out[i] = d[i + 2]; out[i + 1] = d[i + 1]; out[i + 2] = d[i]; out[i + 3] = d[i + 3]; }
  return new Blob([buf], { type: 'image/bmp' });
}

async function encodeICO(c) {
  const sizes = [256, 128, 64, 48, 32, 16];
  const pngs = [];
  for (const s of sizes) {
    const t = document.createElement('canvas'); t.width = t.height = s;
    const x = t.getContext('2d'); x.imageSmoothingQuality = 'high';
    const k = Math.min(s / c.width, s / c.height), w = c.width * k, h = c.height * k;
    x.drawImage(c, (s - w) / 2, (s - h) / 2, w, h);
    pngs.push(new Uint8Array(await (await toBlob(t, 'image/png')).arrayBuffer()));
  }
  const head = 6 + 16 * sizes.length, total = head + pngs.reduce((a, p) => a + p.length, 0);
  const buf = new Uint8Array(total), v = new DataView(buf.buffer);
  v.setUint16(2, 1, true); v.setUint16(4, sizes.length, true);
  let off = head;
  sizes.forEach((s, i) => {
    const e = 6 + 16 * i;
    buf[e] = s === 256 ? 0 : s; buf[e + 1] = s === 256 ? 0 : s; v.setUint16(e + 4, 1, true); v.setUint16(e + 6, 32, true);
    v.setUint32(e + 8, pngs[i].length, true); v.setUint32(e + 12, off, true);
    buf.set(pngs[i], off); off += pngs[i].length;
  });
  return new Blob([buf], { type: 'image/x-icon' });
}

// Minimal GIF encoder (single frame, 256-colour median-cut-free quantiser: 6x7x6 palette + transparency).
function encodeGIF(c) {
  const w = c.width, h = c.height, d = c.getContext('2d').getImageData(0, 0, w, h).data;
  const pal = []; for (let r = 0; r < 6; r++) for (let g = 0; g < 7; g++) for (let b = 0; b < 6; b++) pal.push([r * 51, Math.round(g * 42.5), b * 51]);
  while (pal.length < 255) pal.push([0, 0, 0]); pal.push([0, 0, 0]); // index 255 = transparent
  const idx = new Uint8Array(w * h); let hasAlpha = false;
  for (let i = 0, p = 0; i < d.length; i += 4, p++) {
    if (d[i + 3] < 128) { idx[p] = 255; hasAlpha = true; continue; }
    idx[p] = Math.round(d[i] / 51) * 42 + Math.round(d[i + 1] / 42.5) * 6 + Math.round(d[i + 2] / 51);
  }
  const out = [];
  const w16 = n => out.push(n & 255, (n >> 8) & 255);
  out.push(...[71, 73, 70, 56, 57, 97]); w16(w); w16(h); out.push(0xf7, 0, 0);
  pal.forEach(p => out.push(...p));
  if (hasAlpha) out.push(0x21, 0xf9, 4, 1, 0, 0, 255, 0);
  out.push(0x2c); w16(0); w16(0); w16(w); w16(h); out.push(0);
  // LZW
  const min = 8, clear = 256, eoi = 257; out.push(min);
  let bits = 9, next = 258, dict = new Map(), cur = 0, nb = 0, bytes = [];
  const emit = code => { cur |= code << nb; nb += bits; while (nb >= 8) { bytes.push(cur & 255); cur >>>= 8; nb -= 8; } };
  emit(clear);
  let prefix = idx[0];
  for (let i = 1; i < idx.length; i++) {
    const k = idx[i], key = prefix * 256 + k;
    if (dict.has(key)) { prefix = dict.get(key); continue; }
    emit(prefix);
    if (next < 4096) { dict.set(key, next++); if (next > (1 << bits) && bits < 12) bits++; }
    else { emit(clear); dict = new Map(); next = 258; bits = 9; }
    prefix = k;
  }
  emit(prefix); emit(eoi); if (nb > 0) bytes.push(cur & 255);
  for (let i = 0; i < bytes.length; i += 255) { const chunk = bytes.slice(i, i + 255); out.push(chunk.length, ...chunk); }
  out.push(0, 0x3b);
  return new Blob([new Uint8Array(out)], { type: 'image/gif' });
}

async function encode(c, to, q) {
  const o = OUTPUTS[to];
  if (to === 'jpg') return toBlob(flatten(c, $('bg')?.value || '#ffffff'), o.mime, q);
  if (to === 'png' || to === 'webp' || to === 'avif') return toBlob(c, o.mime, q);
  if (to === 'bmp') return encodeBMP(c);
  if (to === 'ico') return encodeICO(c);
  if (to === 'gif') return encodeGIF(c);
  if (to === 'tiff') {
    const UTIF = await loadScript(TIFF_LIB, 'UTIF');
    const d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data;
    return new Blob([UTIF.encodeImage(d.buffer, c.width, c.height)], { type: 'image/tiff' });
  }
  if (to === 'pdf') {
    const PDFLib = await loadScript(PDF_LIB, 'PDFLib');
    const pdf = await PDFLib.PDFDocument.create();
    const jpg = await toBlob(flatten(c), 'image/jpeg', 0.92);
    const img = await pdf.embedJpg(await jpg.arrayBuffer());
    pdf.addPage([c.width * 0.75, c.height * 0.75]).drawImage(img, { x: 0, y: 0, width: c.width * 0.75, height: c.height * 0.75 });
    return new Blob([await pdf.save()], { type: 'application/pdf' });
  }
}

async function avifSupported() {
  const c = document.createElement('canvas'); c.width = c.height = 2;
  return new Promise(r => c.toBlob(b => r(!!b && b.type === 'image/avif'), 'image/avif'));
}

// ---------- UI ----------
const results = [];
export async function initConverter(preset = {}) {
  const sel = $('to');
  const avif = await avifSupported();
  sel.innerHTML = Object.entries(OUTPUTS).filter(([k]) => k !== 'avif' || avif)
    .map(([k, o]) => `<option value="${k}">${o.label}</option>`).join('');
  let saved = null; try { saved = localStorage.getItem('conv_to'); } catch {}
  sel.value = preset.to || saved || 'jpg';
  if (!sel.value || !OUTPUTS[sel.value]) {
    sel.value = 'webp';
    if (preset.to === 'avif') {
      const w = document.createElement('p'); w.className = 'warn';
      w.textContent = 'This browser cannot save AVIF files, so WebP (similar size and quality) is selected. Chrome and Edge on desktop or Android can save AVIF.';
      sel.closest('label, div, p')?.after(w);
    }
  }
  const q = $('q');
  const sync = () => {
    $('qwrap').hidden = !OUTPUTS[sel.value].lossy; $('bgwrap').hidden = sel.value !== 'jpg';
    try { if (!preset.to) localStorage.setItem('conv_to', sel.value); } catch {}
  };
  sel.onchange = sync; sync();
  q.oninput = () => $('qv').textContent = q.value;

  setupDrop($('drop'), $('file'), async files => {
    $('work').hidden = false;
    for (const f of files) {
      const li = document.createElement('li');
      li.innerHTML = '<span class="name"></span><span class="st">Menukar…</span>';
      li.querySelector('.name').textContent = f.name;
      $('list').appendChild(li);
      try {
        const to = sel.value;
        if (isHeicFile(f)) li.querySelector('.st').textContent = 'Memuatkan penyahkod HEIC…';
        const c = resize(await decode(f), +$('maxw').value);
        const blob = await encode(c, to, +q.value / 100);
        const name = baseName(f.name) + '.' + to;
        results.push({ blob, name });
        li.querySelector('.st').innerHTML = `${fmtSize(f.size)} → <b>${OUTPUTS[to].label}</b> ${fmtSize(blob.size)} <span class="ok">✓</span>`;
        const b = document.createElement('button'); b.textContent = 'Muat turun'; b.onclick = () => download(blob, name); li.appendChild(b);
        saveHistory(blob, name, 'Image converter'); track('convert', { from: (f.name.split('.').pop() || '').toLowerCase(), to });
      } catch (e) {
        console.error(e);
        li.querySelector('.st').textContent = 'Gagal: ' + (e.message || e) + ' (format tidak disokong atau fail rosak)';
      }
      $('summary').textContent = `${results.length} fail ditukar`;
    }
  });
  $('all').onclick = async () => { for (const r of results) { download(r.blob, r.name); await new Promise(s => setTimeout(s, 350)); } };
}
