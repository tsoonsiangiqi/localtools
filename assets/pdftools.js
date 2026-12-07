// PDF to JPG/PNG, Split PDF, Compress PDF — all in the browser (pdf.js + pdf-lib).
import { setupDrop, download, fmtSize, baseName, track, saveHistory } from './common.js';

const $ = id => document.getElementById(id);
let pdfjs = null;
async function getPdfjs() {
  if (!pdfjs) {
    pdfjs = await import(new URL('vendor/pdfjs/pdf.min.mjs', import.meta.url).href);
    pdfjs.GlobalWorkerOptions.workerSrc = new URL('vendor/pdfjs/pdf.worker.min.mjs', import.meta.url).href;
  }
  return pdfjs;
}
function getPdfLib() {
  if (window.PDFLib) return Promise.resolve(window.PDFLib);
  return new Promise((res, rej) => {
    const s = document.createElement('script'); s.src = new URL('vendor/pdf-lib.min.js', import.meta.url).href;
    s.onload = () => res(window.PDFLib); s.onerror = () => rej(new Error('Could not load PDF library'));
    document.head.appendChild(s);
  });
}

// ---------- tiny ZIP writer (stored, no compression) ----------
const CRC = (() => { const t = new Uint32Array(256); for (let n = 0; n < 256; n++) { let c = n; for (let k = 0; k < 8; k++) c = c & 1 ? 0xEDB88320 ^ (c >>> 1) : c >>> 1; t[n] = c >>> 0; } return t; })();
function crc32(u8) { let c = 0xFFFFFFFF; for (let i = 0; i < u8.length; i++) c = CRC[(c ^ u8[i]) & 255] ^ (c >>> 8); return (c ^ 0xFFFFFFFF) >>> 0; }
export async function makeZip(files) { // [{name, blob}]
  const parts = [], central = []; let offset = 0;
  for (const f of files) {
    const data = new Uint8Array(await f.blob.arrayBuffer()), name = new TextEncoder().encode(f.name), crc = crc32(data);
    const h = new DataView(new ArrayBuffer(30));
    h.setUint32(0, 0x04034b50, true); h.setUint16(4, 20, true); h.setUint16(6, 0x0800, true);
    h.setUint32(14, crc, true); h.setUint32(18, data.length, true); h.setUint32(22, data.length, true); h.setUint16(26, name.length, true);
    parts.push(h.buffer, name, data);
    const c = new DataView(new ArrayBuffer(46));
    c.setUint32(0, 0x02014b50, true); c.setUint16(4, 20, true); c.setUint16(6, 20, true); c.setUint16(8, 0x0800, true);
    c.setUint32(16, crc, true); c.setUint32(20, data.length, true); c.setUint32(24, data.length, true); c.setUint16(28, name.length, true);
    c.setUint32(42, offset, true);
    central.push(c.buffer, name);
    offset += 30 + name.length + data.length;
  }
  const csize = central.reduce((a, b) => a + (b.byteLength ?? b.length), 0);
  const e = new DataView(new ArrayBuffer(22));
  e.setUint32(0, 0x06054b50, true); e.setUint16(8, files.length, true); e.setUint16(10, files.length, true);
  e.setUint32(12, csize, true); e.setUint32(16, offset, true);
  return new Blob([...parts, ...central, e.buffer], { type: 'application/zip' });
}

async function renderPage(page, scale, mime, quality) {
  const vp = page.getViewport({ scale });
  const c = document.createElement('canvas'); c.width = Math.round(vp.width); c.height = Math.round(vp.height);
  const x = c.getContext('2d'); x.fillStyle = '#fff'; x.fillRect(0, 0, c.width, c.height);
  await page.render({ canvasContext: x, viewport: vp, canvas: c }).promise;
  const blob = await new Promise(r => c.toBlob(r, mime, quality));
  return { blob, w: vp.width, h: vp.height, cw: c.width, ch: c.height };
}

function parseRanges(str, n) {
  const groups = [];
  for (const part of str.split(',').map(s => s.trim()).filter(Boolean)) {
    const m = part.match(/^(\d+)\s*(?:-\s*(\d+))?$/);
    if (!m) throw new Error('Invalid range: ' + part);
    const a = +m[1], b = m[2] ? +m[2] : a;
    if (a < 1 || b > n || a > b) throw new Error('Pages must be between 1 and ' + n);
    groups.push(Array.from({ length: b - a + 1 }, (_, i) => a - 1 + i));
  }
  return groups;
}

function status(msg) { $('status').innerHTML = msg; }
function progress(p) { $('bar').style.width = Math.round(p * 100) + '%'; }
function result(blob, name, label) {
  const li = document.createElement('li');
  li.innerHTML = `<span class="name"></span><span class="st">${fmtSize(blob.size)}</span>`;
  li.querySelector('.name').textContent = name;
  const b = document.createElement('button'); b.textContent = label || 'Download'; b.onclick = () => download(blob, name);
  li.appendChild(b); $('list').appendChild(li);
  saveHistory(blob, name, document.title.split(' –')[0]);
}

export function initPdfTool(kind) {
  setupDrop($('drop'), $('file'), async files => {
    const f = files.find(x => x.type === 'application/pdf' || /\.pdf$/i.test(x.name));
    if (!f) return alert('Please choose a PDF file.');
    $('work').hidden = false; $('list').innerHTML = ''; progress(0.02);
    try {
      const data = new Uint8Array(await f.arrayBuffer());
      if (kind === 'pdf2img') {
        const lib = await getPdfjs();
        const doc = await lib.getDocument({ data: data.slice() }).promise;
        const fmt = $('fmt').value, mime = fmt === 'png' ? 'image/png' : 'image/jpeg', scale = +$('dpi').value / 72;
        const out = [];
        for (let i = 1; i <= doc.numPages; i++) {
          status(`Converting page ${i} of ${doc.numPages}…`); progress(i / doc.numPages);
          const r = await renderPage(await doc.getPage(i), scale, mime, 0.92);
          out.push({ blob: r.blob, name: `${baseName(f.name)}-page-${String(i).padStart(2, '0')}.${fmt}` });
        }
        if (out.length > 1) result(await makeZip(out), `${baseName(f.name)}-${fmt}.zip`, 'Download ZIP');
        out.forEach(o => result(o.blob, o.name));
        status(`<span class="ok">Done!</span> ${out.length} page(s) converted.`);
        track('pdf2img', { to: fmt });
      } else if (kind === 'split') {
        const PDFLib = await getPdfLib();
        const src = await PDFLib.PDFDocument.load(data, { ignoreEncryption: false });
        const n = src.getPageCount();
        const mode = $('mode').value;
        const groups = mode === 'all' ? Array.from({ length: n }, (_, i) => [i]) : parseRanges($('ranges').value, n);
        const out = [];
        for (const [gi, g] of groups.entries()) {
          status(`Creating file ${gi + 1} of ${groups.length}…`); progress((gi + 1) / groups.length);
          const d = await PDFLib.PDFDocument.create();
          (await d.copyPages(src, g)).forEach(p => d.addPage(p));
          const label = g.length === 1 ? `page-${g[0] + 1}` : `pages-${g[0] + 1}-${g[g.length - 1] + 1}`;
          out.push({ blob: new Blob([await d.save()], { type: 'application/pdf' }), name: `${baseName(f.name)}-${label}.pdf` });
        }
        if (out.length > 1) result(await makeZip(out), `${baseName(f.name)}-split.zip`, 'Download ZIP');
        out.forEach(o => result(o.blob, o.name));
        status(`<span class="ok">Done!</span> ${n} page(s) → ${out.length} file(s).`);
        track('split_pdf', { files: out.length });
      } else if (kind === 'compress') {
        const lib = await getPdfjs(), PDFLib = await getPdfLib();
        const doc = await lib.getDocument({ data: data.slice() }).promise;
        const [dpi, q] = $('level').value.split(':').map(Number);
        const outDoc = await PDFLib.PDFDocument.create();
        for (let i = 1; i <= doc.numPages; i++) {
          status(`Compressing page ${i} of ${doc.numPages}…`); progress(i / doc.numPages);
          const r = await renderPage(await doc.getPage(i), dpi / 72, 'image/jpeg', q);
          const img = await outDoc.embedJpg(await r.blob.arrayBuffer());
          const w = r.w * 72 / dpi, h = r.h * 72 / dpi;
          outDoc.addPage([w, h]).drawImage(img, { x: 0, y: 0, width: w, height: h });
        }
        let blob = new Blob([await outDoc.save()], { type: 'application/pdf' });
        const saved = 1 - blob.size / f.size;
        if (blob.size >= f.size) {
          status(`This PDF is already well compressed (${fmtSize(f.size)}). Try a stronger level.`);
        } else {
          result(blob, `${baseName(f.name)}-compressed.pdf`);
          status(`<span class="ok">Done!</span> ${fmtSize(f.size)} → <b>${fmtSize(blob.size)}</b> (−${Math.round(saved * 100)}%).`);
        }
        track('compress_pdf', { level: $('level').selectedIndex });
      }
      progress(1);
    } catch (e) {
      console.error(e);
      status('Could not process this PDF: ' + (e.message || e) + (/encrypt|password/i.test(e.message || '') ? ' (password-protected PDFs are not supported)' : ''));
    }
  });
}
