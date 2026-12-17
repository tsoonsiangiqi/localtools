const escH = s => String(s).replace(/[&<>"']/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[c]));
// PDF to JPG/PNG, Split PDF, Compress PDF, Word to PDF — all in the browser (pdf.js, pdf-lib, docx-preview, html2canvas).
import { setupDrop, download, fmtSize, baseName, track, saveHistory } from './common.js';

const $ = id => document.getElementById(id);
const DOCX_PREVIEW = 'https://cdn.jsdelivr.net/npm/docx-preview@0.4.1/+esm';   // Apache-2.0
const HTML2CANVAS = 'https://cdn.jsdelivr.net/npm/html2canvas@1.4.1/+esm';      // MIT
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


// ---------- Word (.docx) to PDF ----------
const DOCX_OPTS = { className: 'docx', inWrapper: false, breakPages: true, ignoreLastRenderedPageBreak: false,
  experimental: true, useBase64URL: true, renderHeaders: true, renderFooters: true, renderFootnotes: true, renderEndnotes: true };

// Find a row close to `y` (searching upwards) that is blank, so a page cut does not slice through a line of text.
function blankRowNear(ctx, width, y, maxUp) {
  const top = Math.max(0, y - maxUp), h = y - top;
  if (h <= 0) return y;
  const d = ctx.getImageData(0, top, width, h).data;
  for (let r = h - 1; r >= 0; r--) {
    let blank = true;
    for (let x = 0; x < width; x += 2) { const i = (r * width + x) * 4; if (d[i] < 245 || d[i + 1] < 245 || d[i + 2] < 245) { blank = false; break; } }
    if (blank) return top + r;
  }
  return y;
}

function isBlank(ctx, width, y0, y1) {
  if (y1 - y0 <= 0) return true;
  const d = ctx.getImageData(0, y0, width, y1 - y0).data;
  for (let i = 0; i < d.length; i += 8) if (d[i] < 245 || d[i + 1] < 245 || d[i + 2] < 245) return false;
  return true;
}

async function docxToPdf(buf, onProgress) {
  const [{ renderAsync }, h2c, PDFLib] = await Promise.all([import(DOCX_PREVIEW), import(HTML2CANVAS), getPdfLib()]);
  const html2canvas = h2c.default || h2c;
  const stage = document.createElement('div'); stage.className = 'docx-stage';
  const styles = document.createElement('div');
  document.body.append(styles, stage);
  try {
    await renderAsync(buf, stage, styles, DOCX_OPTS);
    await document.fonts.ready;
    await Promise.all([...stage.querySelectorAll('img')].map(i => i.decode().catch(() => {})));
    const secs = [...stage.querySelectorAll('section.docx')];
    if (!secs.length) throw new Error('No pages found in this document');
    const out = await PDFLib.PDFDocument.create();
    const pages = [];
    const SCALE = 2;
    for (const [si, sec] of secs.entries()) {
      onProgress?.(si / secs.length, si + 1, secs.length);
      const cs = getComputedStyle(sec);
      const pw = sec.offsetWidth, ph = parseFloat(cs.minHeight) || pw * 1.4142;
      const padT = parseFloat(cs.paddingTop) || 0, padB = parseFloat(cs.paddingBottom) || 0;
      const full = await html2canvas(sec, { scale: SCALE, backgroundColor: '#ffffff', useCORS: true, logging: false });
      const W = full.width, PH = Math.round(ph * SCALE), fctx = full.getContext('2d', { willReadFrequently: true });
      // Sections taller than one page (documents saved without page-break markers) are cut into pages.
      let y = 0, first = true;
      while (y < full.height - 4) {
        const page = document.createElement('canvas'); page.width = W; page.height = PH;
        const pctx = page.getContext('2d'); pctx.fillStyle = '#fff'; pctx.fillRect(0, 0, W, PH);
        const destY = first ? 0 : Math.round(padT * SCALE);
        const room = PH - destY - (full.height - y > PH - destY ? Math.round(padB * SCALE) : 0);
        let cut = Math.min(full.height, y + room);
        if (cut < full.height) cut = blankRowNear(fctx, W, cut, Math.round(PH * 0.15));
        if (!first && isBlank(fctx, W, y, full.height)) break;
        pctx.drawImage(full, 0, y, W, cut - y, 0, destY, W, cut - y);
        pages.push({ canvas: page, w: pw * 0.75, h: ph * 0.75 });
        y = cut; first = false;
        if (full.height <= PH) break;
      }
    }
    for (const [i, p] of pages.entries()) {
      onProgress?.(0.9 + 0.1 * i / pages.length);
      const blob = await new Promise(r => p.canvas.toBlob(r, 'image/jpeg', 0.92));
      const img = await out.embedJpg(await blob.arrayBuffer());
      out.addPage([p.w, p.h]).drawImage(img, { x: 0, y: 0, width: p.w, height: p.h });
    }
    return { blob: new Blob([await out.save()], { type: 'application/pdf' }), pages };
  } finally { stage.remove(); styles.remove(); }
}

// Print route: the browser's own "Save as PDF" keeps text selectable and searchable.
async function printDocx(buf) {
  const { renderAsync } = await import(DOCX_PREVIEW);
  const fr = document.createElement('iframe');
  fr.style.cssText = 'position:fixed;right:0;bottom:0;width:0;height:0;border:0';
  document.body.appendChild(fr);
  const d = fr.contentDocument;
  d.open(); d.write('<!DOCTYPE html><html><head></head><body></body></html>'); d.close();
  await renderAsync(buf, d.body, d.head, DOCX_OPTS);
  const sec = d.querySelector('section.docx');
  const w = sec?.offsetWidth || 794, h = parseFloat(fr.contentWindow.getComputedStyle(sec).minHeight) || 1123;
  const st = d.createElement('style');
  st.textContent = `@page{size:${w * 0.75}pt ${h * 0.75}pt;margin:0}html,body{margin:0;padding:0;background:#fff}
    section.docx{margin:0!important;box-shadow:none!important;break-after:page}section.docx:last-of-type{break-after:auto}`;
  d.head.appendChild(st);
  await d.fonts?.ready;
  fr.contentWindow.focus(); fr.contentWindow.print();
  setTimeout(() => fr.remove(), 60000);
}

function initWordTool() {
  let last = null;
  setupDrop($('drop'), $('file'), async files => {
    const f = files[0];
    if (!f) return;
    if (/\.doc$/i.test(f.name) || f.type === 'application/msword') return alert('This is an old .doc file. Open it in Word, Google Docs or LibreOffice, choose “Save as .docx”, then convert it here.');
    if (!/\.docx$/i.test(f.name) && !/officedocument\.wordprocessingml/.test(f.type)) return alert('Please choose a Word file (.docx).');
    $('work').hidden = false; $('list').innerHTML = ''; $('preview').innerHTML = ''; $('printbox').hidden = true; progress(0.03);
    status('Loading Word reader…');
    try {
      const buf = await f.arrayBuffer(); last = buf;
      const { blob, pages } = await docxToPdf(buf, (p, i, n) => { progress(p); if (i) status(`Rendering page ${i} of ${n}…`); });
      pages.slice(0, 30).forEach(p => { const c = p.canvas; c.style.width = Math.min(560, c.width / 2) + 'px'; $('preview').appendChild(c); });
      const name = baseName(f.name) + '.pdf';
      result(blob, name);
      download(blob, name);
      $('printbox').hidden = false;
      status(`<span class="ok">Done!</span> ${pages.length} page(s) · ${fmtSize(blob.size)}. Check the preview below.`);
      progress(1);
      track('word2pdf', { pages: pages.length });
    } catch (e) {
      console.error(e);
      status('Could not convert this file: ' + escH(e.message || e) + '. If it is password-protected, remove the password first.');
    }
  });
  $('print').onclick = () => last && printDocx(last).catch(e => alert('Print failed: ' + e.message));
}

export function initPdfTool(kind) {
  if (kind === 'word2pdf') return initWordTool();
  if (['rotate', 'organize', 'numbers', 'watermark', 'sign', 'pdf2text'].includes(kind)) return import('./pdftools2.js').then(m => m.init(kind));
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
        const target = +($('target')?.value || 0);
        const chosen = $('level').value.split(':').map(Number);
        // With a size limit, step down through stronger settings until the file fits.
        const LADDER = [[150, 0.75], [130, 0.68], [110, 0.6], [96, 0.52], [84, 0.46], [72, 0.42], [62, 0.36], [50, 0.3], [40, 0.25]];
        const tries = target ? LADDER.filter(([d]) => d <= chosen[0]) : [chosen];
        const build = async ([dpi, q], ti) => {
          const outDoc = await PDFLib.PDFDocument.create();
          for (let i = 1; i <= doc.numPages; i++) {
            status(target ? `Trying to reach ${fmtSize(target)} · step ${ti + 1} · page ${i} of ${doc.numPages}…` : `Compressing page ${i} of ${doc.numPages}…`);
            progress(((ti + i / doc.numPages) / tries.length));
            const r = await renderPage(await doc.getPage(i), dpi / 72, 'image/jpeg', q);
            const img = await outDoc.embedJpg(await r.blob.arrayBuffer());
            const w = r.w * 72 / dpi, h = r.h * 72 / dpi;
            outDoc.addPage([w, h]).drawImage(img, { x: 0, y: 0, width: w, height: h });
          }
          return new Blob([await outDoc.save()], { type: 'application/pdf' });
        };
        let blob = null;
        if (target && f.size <= target) {
          blob = new Blob([data], { type: 'application/pdf' });
          status(`Your PDF is already ${fmtSize(f.size)}, under ${fmtSize(target)}. No compression needed.`);
        } else {
          for (const [ti, t] of tries.entries()) { blob = await build(t, ti); if (!target || blob.size <= target) break; }
          const saved = 1 - blob.size / f.size;
          if (blob.size >= f.size) {
            status(`This PDF is already well compressed (${fmtSize(f.size)}). Try a stronger level.`); blob = null;
          } else {
            result(blob, `${baseName(f.name)}-compressed.pdf`);
            const miss = target && blob.size > target ? ` <b>Could not reach ${fmtSize(target)}</b> — this is the smallest possible; try splitting the PDF.` : '';
            status(`<span class="ok">Done!</span> ${fmtSize(f.size)} → <b>${fmtSize(blob.size)}</b> (−${Math.round(saved * 100)}%).${miss}`);
          }
        }
        track('compress_pdf', { level: $('level').selectedIndex, target: +($('target')?.value || 0) });
      }
      progress(1);
    } catch (e) {
      console.error(e);
      status('Could not process this PDF: ' + escH(e.message || e) + (/encrypt|password/i.test(e.message || '') ? ' (password-protected PDFs are not supported)' : ''));
    }
  });
}
