// Rotate, Organize (reorder / delete pages), Page numbers, Watermark, Sign PDF, PDF to Text — all in the browser.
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
const status = m => { $('status').innerHTML = m; };
const progress = p => { $('bar').style.width = Math.round(p * 100) + '%'; };
function result(blob, name) {
  const li = document.createElement('li');
  li.innerHTML = `<span class="name"></span><span class="st">${fmtSize(blob.size)}</span>`;
  li.querySelector('.name').textContent = name;
  const b = document.createElement('button'); b.textContent = 'Download'; b.onclick = () => download(blob, name);
  li.appendChild(b); $('list').appendChild(li);
  saveHistory(blob, name, document.title.split(' –')[0]);
}
async function finish(doc, name, ev, params) {
  const blob = new Blob([await doc.save()], { type: 'application/pdf' });
  result(blob, name); download(blob, name);
  status(`<span class="ok">Done!</span> ${doc.getPageCount()} page(s) · ${fmtSize(blob.size)}.`);
  progress(1); track(ev, params);
}
function pagesFor(spec, n) {
  if (spec === 'all') return [...Array(n).keys()];
  if (spec === 'odd') return [...Array(n).keys()].filter(i => i % 2 === 0);
  if (spec === 'even') return [...Array(n).keys()].filter(i => i % 2 === 1);
  const out = new Set();
  for (const part of spec.split(',')) {
    const m = part.trim().match(/^(\d+)\s*(?:-\s*(\d+))?$/); if (!m) continue;
    const a = +m[1], b = m[2] ? +m[2] : a;
    for (let i = Math.min(a, b); i <= Math.max(a, b); i++) if (i >= 1 && i <= n) out.add(i - 1);
  }
  return [...out].sort((x, y) => x - y);
}
const pageSpec = () => $('which').value === 'custom' ? $('custom').value : $('which').value;

// Text drawn as an image, so any language (Chinese, Thai, Korean…) works in the PDF.
function textImage(text, px, color) {
  const c = document.createElement('canvas'), x = c.getContext('2d');
  const font = `bold ${px}px system-ui, -apple-system, "Segoe UI", "Noto Sans", "PingFang SC", "Microsoft YaHei", sans-serif`;
  x.font = font; const w = Math.ceil(x.measureText(text).width) + 8;
  c.width = w; c.height = Math.ceil(px * 1.35);
  x.font = font; x.fillStyle = color; x.textBaseline = 'middle'; x.fillText(text, 4, c.height / 2);
  return new Promise(r => c.toBlob(b => r({ blob: b, w: c.width, h: c.height }), 'image/png'));
}

async function thumb(page, width) {
  const vp1 = page.getViewport({ scale: 1 });
  const vp = page.getViewport({ scale: width / vp1.width });
  const c = document.createElement('canvas'); c.width = Math.round(vp.width); c.height = Math.round(vp.height);
  await page.render({ canvasContext: c.getContext('2d'), viewport: vp }).promise;
  return c;
}

// ---------------- tools ----------------
const TOOLS = {
  async rotate(f, data) {
    const PDFLib = await getPdfLib();
    const doc = await PDFLib.PDFDocument.load(data);
    const idx = pagesFor(pageSpec(), doc.getPageCount()), by = +$('angle').value;
    if (!idx.length) return status('No pages match. Check the page numbers.');
    idx.forEach(i => { const p = doc.getPage(i); p.setRotation(PDFLib.degrees((p.getRotation().angle + by + 360) % 360)); });
    await finish(doc, `${baseName(f.name)}-rotated.pdf`, 'rotate_pdf', { pages: idx.length });
  },

  async numbers(f, data) {
    const PDFLib = await getPdfLib();
    const doc = await PDFLib.PDFDocument.load(data);
    const font = await doc.embedFont(PDFLib.StandardFonts.Helvetica);
    const n = doc.getPageCount(), idx = pagesFor(pageSpec(), n), start = parseInt($('start').value) || 1;
    const pos = $('pos').value, size = +$('fsize').value, fmtv = $('fmt').value;
    idx.forEach((i, k) => {
      const p = doc.getPage(i), { width, height } = p.getSize(), num = start + k, total = start + idx.length - 1;
      const t = fmtv.replace('{n}', num).replace('{t}', total);
      const tw = font.widthOfTextAtSize(t, size), m = 28;
      const x = pos.endsWith('left') ? m : pos.endsWith('right') ? width - m - tw : (width - tw) / 2;
      const y = pos.startsWith('top') ? height - m - size : m;
      p.drawText(t, { x, y, size, font, color: PDFLib.rgb(0.2, 0.2, 0.2) });
    });
    await finish(doc, `${baseName(f.name)}-numbered.pdf`, 'page_numbers', { pos });
  },

  async watermark(f, data) {
    const text = $('wtext').value.trim(); if (!text) return status('Type the watermark text first.');
    const PDFLib = await getPdfLib();
    const doc = await PDFLib.PDFDocument.load(data);
    const im = await textImage(text, 160, $('wcolor').value);
    const png = await doc.embedPng(await im.blob.arrayBuffer());
    const idx = pagesFor(pageSpec(), doc.getPageCount()), op = +$('wop').value, diag = $('wangle').value === 'diag';
    idx.forEach(i => {
      const p = doc.getPage(i), { width, height } = p.getSize();
      const target = (diag ? Math.hypot(width, height) : width) * (+$('wsize').value);
      const s = target / im.w, w = im.w * s, h = im.h * s;
      const a = diag ? Math.atan2(height, width) : 0;
      const x = width / 2 - (w / 2) * Math.cos(a) + (h / 2) * Math.sin(a);
      const y = height / 2 - (w / 2) * Math.sin(a) - (h / 2) * Math.cos(a);
      p.drawImage(png, { x, y, width: w, height: h, opacity: op, rotate: PDFLib.degrees(a * 180 / Math.PI) });
    });
    await finish(doc, `${baseName(f.name)}-watermarked.pdf`, 'watermark_pdf', { pages: idx.length });
  },

  async pdf2text(f, data) {
    const lib = await getPdfjs();
    const doc = await lib.getDocument({ data }).promise;
    let out = '', chars = 0;
    for (let i = 1; i <= doc.numPages; i++) {
      status(`Reading page ${i} of ${doc.numPages}…`); progress(i / doc.numPages);
      const tc = await (await doc.getPage(i)).getTextContent();
      let line = '', lastY = null;
      const lines = [];
      for (const it of tc.items) {
        if (!('str' in it)) continue;
        const y = Math.round(it.transform[5]);
        if (lastY !== null && Math.abs(y - lastY) > 2) { lines.push(line); line = ''; }
        line += it.str; if (it.hasEOL) { lines.push(line); line = ''; lastY = null; continue; }
        lastY = y;
      }
      if (line) lines.push(line);
      const txt = lines.map(s => s.replace(/\s+$/, '')).join('\n').replace(/\n{3,}/g, '\n\n');
      chars += txt.replace(/\s/g, '').length;
      out += (doc.numPages > 1 ? `--- Page ${i} ---\n` : '') + txt + '\n\n';
    }
    $('textout').hidden = false; $('txt').value = out.trim();
    const blob = new Blob([out.trim()], { type: 'text/plain;charset=utf-8' });
    result(blob, `${baseName(f.name)}.txt`);
    status(chars ? `<span class="ok">Done!</span> ${doc.numPages} page(s), ${chars.toLocaleString()} characters.`
      : 'No text found. This PDF is probably a scan (pictures of pages), which has no text to extract.');
    progress(1); track('pdf2text', { pages: doc.numPages });
  },
};

// ---------------- Organize (thumbnails, reorder, rotate, delete) ----------------
async function organize(f, data) {
  const lib = await getPdfjs();
  const doc = await lib.getDocument({ data: data.slice() }).promise;
  const pages = [];
  $('pages').innerHTML = '';
  for (let i = 1; i <= doc.numPages; i++) {
    status(`Loading page ${i} of ${doc.numPages}…`); progress(i / doc.numPages);
    pages.push({ src: i - 1, rot: 0, url: (await thumb(await doc.getPage(i), 180)).toDataURL('image/jpeg', 0.7) });
  }
  let drag = -1;
  const render = () => {
    $('pages').innerHTML = '';
    pages.forEach((p, i) => {
      const d = document.createElement('div'); d.className = 'thumb'; d.draggable = true;
      d.innerHTML = `<span class="num">${i + 1}</span><div class="pic"><img alt="Page ${p.src + 1}" style="transform:rotate(${p.rot}deg)"></div>
        <div class="tb"><button data-a="rot" title="Rotate">⟳</button><button data-a="left" title="Move left">←</button><button data-a="right" title="Move right">→</button><button data-a="del" title="Delete page">✕</button></div>
        <small class="name">Page ${p.src + 1}</small>`;
      d.querySelector('img').src = p.url;
      d.onclick = e => {
        const a = e.target.dataset.a; if (!a) return;
        if (a === 'del') pages.splice(i, 1);
        if (a === 'rot') p.rot = (p.rot + 90) % 360;
        if (a === 'left' && i > 0) [pages[i - 1], pages[i]] = [pages[i], pages[i - 1]];
        if (a === 'right' && i < pages.length - 1) [pages[i + 1], pages[i]] = [pages[i], pages[i + 1]];
        render();
      };
      d.ondragstart = () => { drag = i; d.classList.add('dragging'); };
      d.ondragend = () => d.classList.remove('dragging');
      d.ondragover = e => e.preventDefault();
      d.ondrop = e => { e.preventDefault(); e.stopPropagation(); if (drag < 0 || drag === i) return; const [m] = pages.splice(drag, 1); pages.splice(i, 0, m); drag = -1; render(); };
      $('pages').appendChild(d);
    });
    status(`${pages.length} page(s). Drag to reorder, ⟳ to rotate, ✕ to delete, then save.`);
  };
  render();
  $('save').hidden = false;
  $('save').onclick = async () => {
    if (!pages.length) return status('All pages were deleted. Add at least one page.');
    const PDFLib = await getPdfLib();
    const src = await PDFLib.PDFDocument.load(data);
    const out = await PDFLib.PDFDocument.create();
    const copied = await out.copyPages(src, pages.map(p => p.src));
    copied.forEach((pg, k) => { if (pages[k].rot) pg.setRotation(PDFLib.degrees((pg.getRotation().angle + pages[k].rot) % 360)); out.addPage(pg); });
    $('list').innerHTML = '';
    await finish(out, `${baseName(f.name)}-organized.pdf`, 'organize_pdf', { pages: pages.length });
  };
}

// ---------------- Sign PDF ----------------
function signaturePad() {
  const c = $('pad'), x = c.getContext('2d');
  const fit = () => { const r = c.getBoundingClientRect(); c.width = r.width * 2; c.height = r.height * 2; x.lineWidth = 5; x.lineCap = x.lineJoin = 'round'; x.strokeStyle = $('ink').value; };
  fit();
  let down = false, last = null, drawn = false;
  const pt = e => { const r = c.getBoundingClientRect(); return [(e.clientX - r.left) * 2, (e.clientY - r.top) * 2]; };
  c.onpointerdown = e => { down = true; last = pt(e); c.setPointerCapture(e.pointerId); };
  c.onpointermove = e => { if (!down) return; const p = pt(e); x.strokeStyle = $('ink').value; x.beginPath(); x.moveTo(...last); x.lineTo(...p); x.stroke(); last = p; drawn = true; };
  c.onpointerup = () => { down = false; };
  $('clear').onclick = () => { x.clearRect(0, 0, c.width, c.height); drawn = false; $('typed').value = ''; };
  return {
    // Signature as a tightly-cropped transparent PNG (drawn, or typed name in a handwriting-style font).
    async image() {
      let src = c;
      const name = $('typed').value.trim();
      if (name) {
        src = document.createElement('canvas'); const t = src.getContext('2d');
        const font = '120px "Segoe Script", "Brush Script MT", "Snell Roundhand", "Apple Chancery", cursive';
        t.font = font; src.width = Math.ceil(t.measureText(name).width) + 40; src.height = 180;
        t.font = font; t.fillStyle = $('ink').value; t.textBaseline = 'middle'; t.fillText(name, 20, 90);
      } else if (!drawn) return null;
      const d = src.getContext('2d').getImageData(0, 0, src.width, src.height).data;
      let x0 = src.width, y0 = src.height, x1 = 0, y1 = 0;
      for (let y = 0; y < src.height; y++) for (let xx = 0; xx < src.width; xx++) if (d[(y * src.width + xx) * 4 + 3] > 10) { if (xx < x0) x0 = xx; if (xx > x1) x1 = xx; if (y < y0) y0 = y; if (y > y1) y1 = y; }
      if (x1 <= x0) return null;
      const o = document.createElement('canvas'); o.width = x1 - x0 + 8; o.height = y1 - y0 + 8;
      o.getContext('2d').drawImage(src, x0 - 4, y0 - 4, o.width, o.height, 0, 0, o.width, o.height);
      return { url: o.toDataURL('image/png'), w: o.width, h: o.height };
    },
  };
}

async function sign(f, data) {
  const lib = await getPdfjs();
  const doc = await lib.getDocument({ data: data.slice() }).promise;
  $('signer').hidden = false;
  const pad = signaturePad();
  const marks = [];   // {page, x, y, w (fractions of page width/height), img}
  let cur = 1;
  const show = async () => {
    const holder = $('sheet'); holder.innerHTML = '';
    const page = await doc.getPage(cur);
    const c = await thumb(page, Math.min(700, holder.parentElement.clientWidth - 20));
    holder.style.width = c.width + 'px'; holder.style.height = c.height + 'px';
    holder.appendChild(c);
    marks.filter(m => m.page === cur).forEach(m => {
      const im = new Image(); im.src = m.img.url; im.className = 'sig-mark';
      im.style.cssText = `left:${m.x * 100}%;top:${m.y * 100}%;width:${m.w * 100}%`;
      holder.appendChild(im);
    });
    $('pageno').textContent = `Page ${cur} of ${doc.numPages}`;
  };
  $('prev').onclick = () => { if (cur > 1) { cur--; show(); } };
  $('next').onclick = () => { if (cur < doc.numPages) { cur++; show(); } };
  $('undo').onclick = () => { marks.pop(); show(); };
  $('sheet').onclick = async e => {
    const img = await pad.image();
    if (!img) return alert('Draw your signature or type your name first.');
    const r = $('sheet').getBoundingClientRect();
    const w = +$('sigsize').value, h = w * (r.width / r.height) * (img.h / img.w);
    const x = (e.clientX - r.left) / r.width - w / 2, y = (e.clientY - r.top) / r.height - h / 2;
    marks.push({ page: cur, x: Math.max(0, Math.min(1 - w, x)), y: Math.max(0, Math.min(1 - h, y)), w, h, img });
    show();
  };
  await show();
  status('Draw or type your signature, then click on the page where it should go.');
  $('save').hidden = false;
  $('save').onclick = async () => {
    if (!marks.length) return status('Click on the page to place your signature first.');
    const PDFLib = await getPdfLib();
    const out = await PDFLib.PDFDocument.load(data);
    for (const m of marks) {
      const p = out.getPage(m.page - 1), { width, height } = p.getSize();
      const png = await out.embedPng(m.img.url);
      // pdf.js preview shows the page with its /Rotate applied; for rotated pages we map into unrotated coordinates.
      const rot = p.getRotation().angle % 360;
      let [W, H] = rot % 180 ? [height, width] : [width, height];
      const w = m.w * W, h = m.h * H, vx = m.x * W, vyTop = m.y * H;
      let x, y;
      if (rot === 0) { x = vx; y = H - vyTop - h; }
      else if (rot === 90) { x = vyTop + h; y = vx; }
      else if (rot === 180) { x = W - vx; y = vyTop + h; }
      else { x = width - vyTop - h; y = height - vx; }
      p.drawImage(png, { x, y, width: w, height: h, rotate: PDFLib.degrees(rot) });
    }
    $('list').innerHTML = '';
    await finish(out, `${baseName(f.name)}-signed.pdf`, 'sign_pdf', { marks: marks.length });
  };
}

export function init(kind) {
  const w = $('which');
  if (w) w.onchange = () => { $('cwrap').hidden = w.value !== 'custom'; };
  setupDrop($('drop'), $('file'), async files => {
    const f = files.find(x => x.type === 'application/pdf' || /\.pdf$/i.test(x.name));
    if (!f) return alert('Please choose a PDF file.');
    $('work').hidden = false; $('list').innerHTML = ''; progress(0.03); status('Working…');
    try {
      const data = new Uint8Array(await f.arrayBuffer());
      if (kind === 'organize') return await organize(f, data);
      if (kind === 'sign') return await sign(f, data);
      await TOOLS[kind](f, data);
    } catch (e) {
      console.error(e);
      status('Could not process this PDF: ' + (e.message || e) + (/encrypt|password/i.test(e.message || '') ? ' (password-protected PDFs are not supported)' : ''));
    }
  });
  const copy = $('copy');
  if (copy) copy.onclick = () => { navigator.clipboard.writeText($('txt').value); copy.textContent = 'Copied ✓'; };
}
