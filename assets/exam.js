// Exam form photo & signature resizer: crop/trim to the exact pixel size and hit a KB range (min–max).
// Everything runs in the browser.
import { download, fmtSize, track, saveHistory } from './common.js';
import { decode } from './convert.js';

const toBlob = (c, q) => new Promise(r => c.toBlob(r, 'image/jpeg', q));
const KB = 1024;

// One drop zone per part (photo, signature…), so no page-wide paste or hand-off like the other tools.
function drop(el, input, on) {
  el.addEventListener('click', () => input.click());
  el.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); input.click(); } });
  input.addEventListener('change', () => { if (input.files.length) on([...input.files]); input.value = ''; });
  ['dragenter', 'dragover'].forEach(n => el.addEventListener(n, e => { e.preventDefault(); el.classList.add('over'); }));
  ['dragleave', 'drop'].forEach(n => el.addEventListener(n, e => { e.preventDefault(); el.classList.remove('over'); }));
  el.addEventListener('drop', e => { const f = [...e.dataTransfer.files]; if (f.length) on(f); });
}

async function load(file) {
  try { const b = await createImageBitmap(file); const c = document.createElement('canvas'); c.width = b.width; c.height = b.height; c.getContext('2d').drawImage(b, 0, 0); return c; }
  catch { return decode(file); }
}

// Bounding box of the "ink" (pixels clearly darker than paper), used to trim signatures and thumbs.
function inkBox(c) {
  const k = Math.min(1, 800 / Math.max(c.width, c.height));
  const w = Math.max(1, Math.round(c.width * k)), h = Math.max(1, Math.round(c.height * k));
  const t = document.createElement('canvas'); t.width = w; t.height = h;
  const x = t.getContext('2d'); x.drawImage(c, 0, 0, w, h);
  const d = x.getImageData(0, 0, w, h).data;
  let sum = 0; for (let i = 0; i < d.length; i += 4) sum += d[i] * .3 + d[i + 1] * .59 + d[i + 2] * .11;
  const paper = sum / (w * h), thr = paper - Math.max(40, paper * 0.25);
  let x0 = w, y0 = h, x1 = -1, y1 = -1;
  for (let y = 0; y < h; y++) for (let xx = 0; xx < w; xx++) {
    const i = (y * w + xx) * 4;
    if (d[i] * .3 + d[i + 1] * .59 + d[i + 2] * .11 < thr) { if (xx < x0) x0 = xx; if (xx > x1) x1 = xx; if (y < y0) y0 = y; if (y > y1) y1 = y; }
  }
  if (x1 < 0) return { x: 0, y: 0, w: c.width, h: c.height };
  const pad = 2;
  return { x: Math.max(0, (x0 - pad) / k), y: Math.max(0, (y0 - pad) / k), w: Math.min(c.width, (x1 - x0 + 2 * pad) / k), h: Math.min(c.height, (y1 - y0 + 2 * pad) / k) };
}

// Draw the source into a W×H canvas: photos are cropped to fill, signatures/thumbs are trimmed and centred on white.
function render(src, W, H, mode) {
  const c = document.createElement('canvas'); c.width = W; c.height = H;
  const x = c.getContext('2d'); x.imageSmoothingQuality = 'high';
  x.fillStyle = '#fff'; x.fillRect(0, 0, W, H);
  if (mode === 'photo') {
    const r = W / H; let sw = src.width, sh = src.height, sx = 0, sy = 0;
    if (sw / sh > r) { sw = sh * r; sx = (src.width - sw) / 2; } else { sh = sw / r; sy = (src.height - sh) * 0.35; }
    x.drawImage(src, sx, sy, sw, sh, 0, 0, W, H);
  } else {
    const b = mode === 'doc' ? { x: 0, y: 0, w: src.width, h: src.height } : inkBox(src);
    const m = mode === 'doc' ? 0.02 : 0.08;
    const k = Math.min(W * (1 - 2 * m) / b.w, H * (1 - 2 * m) / b.h);
    const dw = b.w * k, dh = b.h * k;
    x.drawImage(src, b.x, b.y, b.w, b.h, (W - dw) / 2, (H - dh) / 2, dw, dh);
    if (mode === 'sign') {                       // clean grey paper to white, keep the ink
      const im = x.getImageData(0, 0, W, H), d = im.data;
      for (let i = 0; i < d.length; i += 4) { const l = d[i] * .3 + d[i + 1] * .59 + d[i + 2] * .11; if (l > 175) { d[i] = d[i + 1] = d[i + 2] = 255; } }
      x.putImageData(im, 0, 0);
    }
  }
  return c;
}

// Largest JPEG quality whose size is <= max; also reports the size at top quality.
async function encodeRange(c, min, max) {
  const top = await toBlob(c, 0.98);
  if (top.size <= max) return { blob: top, low: top.size < min };
  let lo = 0.1, hi = 0.98, best = null;
  for (let i = 0; i < 8; i++) { const q = (lo + hi) / 2, b = await toBlob(c, q); if (b.size <= max) { best = b; lo = q; } else hi = q; }
  if (!best) return { blob: null };
  return { blob: best, low: best.size < min };
}

async function make(src, s) {
  let W = s.w, H = s.h, out = null;
  const min = s.min * KB, max = s.max * KB;
  for (let step = 0; step < 12; step++) {
    const c = render(src, W, H, s.mode);
    const r = await encodeRange(c, min, max);
    if (r.blob && !r.low) { out = { blob: r.blob, W, H, ok: true }; break; }
    if (!s.flex) { out = { blob: r.blob || await toBlob(c, 0.1), W, H, ok: false, why: r.blob ? 'small' : 'big' }; break; }
    // flexible size: grow when the file is too small, shrink when even low quality is too big
    const f = r.blob ? 1.15 : 0.85;
    const nW = Math.round(W * f), nH = Math.round(H * f);
    if (nW > (s.maxW || s.w * 3) || nW < (s.minW || s.w / 3)) { out = { blob: r.blob || await toBlob(c, 0.1), W, H, ok: false, why: r.blob ? 'small' : 'big' }; break; }
    W = nW; H = nH;
  }
  return out;
}

export function initExam(cfg) {
  document.querySelectorAll('[data-slot]').forEach(card => {
    const s = { ...cfg.slots[+card.dataset.slot] };
    const q = sel => card.querySelector(sel);
    const read = () => { s.w = +q('.w').value || s.w; s.h = +q('.h').value || s.h; s.min = +q('.mn').value || 0; s.max = +q('.mx').value || s.max; };
    drop(q('.drop'), q('input[type=file]'), async files => {
      const f = files[0]; if (!f) return;
      read();
      const st = q('.st'), res = q('.res');
      st.textContent = 'Working…'; res.hidden = true;
      try {
        const src = await load(f);
        const r = await make(src, s);
        const name = s.file + '.jpg';
        q('img').src = URL.createObjectURL(r.blob);
        q('.info').innerHTML = `<b>${r.W}×${r.H} px</b> · <b>${fmtSize(r.blob.size)}</b> · JPG` + (r.ok ? ' <span class="ok">✓ within ' + s.min + '–' + s.max + ' KB</span>'
          : r.why === 'small' ? ` <span class="warn">⚠ below ${s.min} KB even at best quality — use a larger, sharper scan or photo</span>`
          : ` <span class="warn">⚠ still above ${s.max} KB — try a plainer background or a smaller pixel size</span>`);
        q('.dl').onclick = () => download(r.blob, name);
        res.hidden = false; st.textContent = '';
        download(r.blob, name);
        saveHistory(r.blob, name, cfg.name);
        track('exam_resize', { exam: cfg.id, part: s.file, ok: r.ok ? 1 : 0 });
      } catch (e) { console.error(e); st.textContent = 'Could not open this file: ' + (e.message || e); }
    });
  });
}
