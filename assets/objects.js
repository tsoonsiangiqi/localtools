const escH = s => String(s).replace(/[&<>"']/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[c]));
// Remove Objects: paint over something in YOUR photo and AI fills the area in.
// Model: MI-GAN (Picsart AI Research, MIT License) run with onnxruntime-web (MIT), entirely in the browser.
import { setupDrop, download, baseName, track, saveHistory } from './common.js';

const ORT = 'https://cdn.jsdelivr.net/npm/onnxruntime-web@1.20.1/dist/';
const MODEL = 'https://huggingface.co/andraniksargsyan/migan/resolve/main/migan.onnx';
const S = 512;                       // model resolution
const $ = id => document.getElementById(id);

let ort = null, session = null, loading = null;
async function getSession(onProgress) {
  if (session) return session;
  if (loading) return loading;
  loading = (async () => {
    ort = await import(ORT + 'ort.min.mjs');
    ort.env.wasm.wasmPaths = ORT;
    if (self.crossOriginIsolated) ort.env.wasm.numThreads = Math.min(4, navigator.hardwareConcurrency || 1);
    // Keep the model in Cache Storage so the second visit (and the installed app) starts instantly.
    let buf;
    const cache = 'caches' in self ? await caches.open('pf-models') : null;
    const hit = cache && await cache.match(MODEL);
    if (hit) buf = await hit.arrayBuffer();
    else {
      const r = await fetch(MODEL);
      if (!r.ok) throw new Error('Could not download the AI model');
      const total = +r.headers.get('content-length') || 29.5e6, reader = r.body.getReader(), parts = [];
      let got = 0;
      for (;;) { const { done, value } = await reader.read(); if (done) break; parts.push(value); got += value.length; onProgress?.(got / total); }
      const blob = new Blob(parts); buf = await blob.arrayBuffer();
      try { await cache?.put(MODEL, new Response(blob)); } catch {}
    }
    session = await ort.InferenceSession.create(buf, { executionProviders: ['wasm'] });
    return session;
  })();
  try { return await loading; } finally { loading = null; }
}

// Two export styles exist: the bare generator (one float input [1,4,512,512] = [mask − 0.5, image × mask], values in
// [−1, 1], mask 1 = keep) and the "pipeline" export (uint8 inputs `image` [1,3,H,W] and `mask` [1,1,H,W], uint8 output).
export let HOLE = 0;          // pipeline mask value meaning "fill this pixel" (the other value, 255 − HOLE, means keep)
export const setHole = v => { HOLE = v; };
async function inpaint512(rgba, mask) {         // rgba: Uint8ClampedArray S*S*4, mask: Uint8Array S*S (1 = fill)
  const s = await getSession();
  const N = S * S, res = new Uint8ClampedArray(N * 4);
  if (s.inputNames.includes('mask')) {
    const im = new Uint8Array(3 * N), mk = new Uint8Array(N);
    for (let i = 0; i < N; i++) { im[i] = rgba[i * 4]; im[N + i] = rgba[i * 4 + 1]; im[2 * N + i] = rgba[i * 4 + 2]; mk[i] = mask[i] ? HOLE : 255 - HOLE; }
    const imgName = s.inputNames.find(n => n !== 'mask');
    const outT = (await s.run({ [imgName]: new ort.Tensor('uint8', im, [1, 3, S, S]), mask: new ort.Tensor('uint8', mk, [1, 1, S, S]) }))[s.outputNames[0]];
    const o = outT.data, f = outT.type === 'float32';
    for (let i = 0; i < N; i++) {
      const g = v => f ? (v <= 1.001 && v >= -1.001 ? (v + 1) * 127.5 : v) : v;
      res[i * 4] = g(o[i]); res[i * 4 + 1] = g(o[N + i]); res[i * 4 + 2] = g(o[2 * N + i]); res[i * 4 + 3] = 255;
    }
    return res;
  }
  const x = new Float32Array(4 * N);
  for (let i = 0; i < N; i++) {
    const keep = mask[i] ? 0 : 1;
    x[i] = keep - 0.5;
    x[N + i] = (rgba[i * 4] / 127.5 - 1) * keep;
    x[2 * N + i] = (rgba[i * 4 + 1] / 127.5 - 1) * keep;
    x[3 * N + i] = (rgba[i * 4 + 2] / 127.5 - 1) * keep;
  }
  const out = (await s.run({ [s.inputNames[0]]: new ort.Tensor('float32', x, [1, 4, S, S]) }))[s.outputNames[0]].data;
  for (let i = 0; i < N; i++) {
    res[i * 4] = (out[i] + 1) * 127.5; res[i * 4 + 1] = (out[N + i] + 1) * 127.5; res[i * 4 + 2] = (out[2 * N + i] + 1) * 127.5; res[i * 4 + 3] = 255;
  }
  return res;
}

// Inpaint the masked area of a full-size canvas: crop a square around the mask, run at 512, paste back only the masked pixels.
// Inside each crop, every painted pixel is treated as a hole, so the AI never copies a part of the object that is still there.
function maskBox(md, W, x0, y0, x1, y1) {   // bounding box of painted pixels inside [x0,x1)×[y0,y1)
  let a = x1, b = y1, c = -1, d = -1;
  for (let y = y0; y < y1; y++) for (let x = x0; x < x1; x++) if (md[(y * W + x) * 4 + 3] > 20) { if (x < a) a = x; if (x > c) c = x; if (y < b) b = y; if (y > d) d = y; }
  return c < 0 ? null : [a, b, c, d];
}
// Large or long strokes (e.g. a power line across the photo) are done tile by tile so each AI pass stays sharp.
async function inpaintCanvas(img, maskCv, onStep) {
  const W = img.width, H = img.height;
  const md = maskCv.getContext('2d').getImageData(0, 0, W, H).data;
  const box = maskBox(md, W, 0, 0, W, H);
  if (!box) return false;
  const T = 360, [bx0, by0, bx1, by1] = box, tiles = [];
  if (Math.max(bx1 - bx0, by1 - by0) <= T * 1.4) tiles.push(box);
  else for (let ty = by0; ty <= by1; ty += T) for (let tx = bx0; tx <= bx1; tx += T) {
    const b = maskBox(md, W, tx, ty, Math.min(W, tx + T), Math.min(H, ty + T)); if (b) tiles.push(b);
  }
  for (const [i, t] of tiles.entries()) { onStep?.(i + 1, tiles.length); await inpaintBox(img, maskCv, ...t); }
  return true;
}
async function inpaintBox(img, maskCv, x0, y0, x1, y1) {
  const W = img.width, H = img.height;
  // Square crop with plenty of context around the mask.
  let side = Math.max(x1 - x0, y1 - y0) * 2 + 64;
  side = Math.max(side, Math.min(S, W, H)); side = Math.min(side, Math.max(W, H));
  let cx = Math.round((x0 + x1) / 2 - side / 2), cy = Math.round((y0 + y1) / 2 - side / 2);
  cx = Math.max(0, Math.min(W - side, cx)); cy = Math.max(0, Math.min(H - side, cy));
  const cw = Math.min(side, W), ch = Math.min(side, H);
  // Scale crop to 512 × 512.
  const sc = document.createElement('canvas'); sc.width = sc.height = S;
  const sx = sc.getContext('2d', { willReadFrequently: true });
  sx.drawImage(img, cx, cy, cw, ch, 0, 0, S, S);
  const rgba = sx.getImageData(0, 0, S, S).data;
  const mc = document.createElement('canvas'); mc.width = mc.height = S;
  const mx = mc.getContext('2d', { willReadFrequently: true });
  mx.drawImage(maskCv, cx, cy, cw, ch, 0, 0, S, S);
  const m = mx.getImageData(0, 0, S, S).data, mask = new Uint8Array(S * S);
  for (let i = 0; i < S * S; i++) mask[i] = m[i * 4 + 3] > 10 ? 1 : 0;
  // Grow the mask by a few pixels so object edges are fully covered.
  const grown = mask.slice(), R = 4;
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) if (mask[y * S + x])
    for (let dy = -R; dy <= R; dy++) for (let dx = -R; dx <= R; dx++) { const yy = y + dy, xx = x + dx; if (yy >= 0 && yy < S && xx >= 0 && xx < S) grown[yy * S + xx] = 1; }
  const out = await inpaint512(rgba, grown);
  // Paste back: AI pixels only where the (grown) mask is, with a soft edge.
  const oc = document.createElement('canvas'); oc.width = oc.height = S;
  const ox = oc.getContext('2d');
  const od = new ImageData(out, S, S);
  for (let i = 0; i < S * S; i++) od.data[i * 4 + 3] = grown[i] ? 255 : 0;
  ox.putImageData(od, 0, 0);
  const soft = document.createElement('canvas'); soft.width = cw; soft.height = ch;
  const so = soft.getContext('2d');
  so.filter = `blur(${Math.max(1, cw / S * 1.5)}px)`;
  so.drawImage(oc, 0, 0, cw, ch);
  img.getContext('2d').drawImage(soft, cx, cy);
  return true;
}

export function initObjects() {
  const view = $('view'), vx = view.getContext('2d');
  let img = null, maskCv = null, history = [], name = 'photo', painting = false, last = null;

  const redraw = () => {
    vx.clearRect(0, 0, view.width, view.height);
    vx.drawImage(img, 0, 0);
    vx.globalAlpha = 0.5; vx.drawImage(maskCv, 0, 0); vx.globalAlpha = 1;
  };
  const brush = () => +$('brush').value * img.width / view.getBoundingClientRect().width;
  const pos = e => { const r = view.getBoundingClientRect(); return [(e.clientX - r.left) * img.width / r.width, (e.clientY - r.top) * img.height / r.height]; };
  const dab = (a, b) => {
    const m = maskCv.getContext('2d'); m.strokeStyle = m.fillStyle = '#ff2d55'; m.lineWidth = brush(); m.lineCap = m.lineJoin = 'round';
    m.beginPath(); m.moveTo(...a); m.lineTo(...b); m.stroke();
  };
  view.onpointerdown = e => { if (!img) return; $('hint').hidden = true; painting = true; last = pos(e); dab(last, last); redraw(); view.setPointerCapture(e.pointerId); };
  // The red dot is drawn by us on top of the photo (not a browser cursor image, which browsers cap at a small size),
  // so it is always exactly the size of the brush. The normal mouse arrow is hidden over the photo.
  let dot = $('dot');
  if (!dot) { dot = document.createElement('div'); dot.id = 'dot'; dot.className = 'brush-dot'; view.parentElement.appendChild(dot); }
  view.style.cursor = 'none';
  let flashT = 0, over = false;
  const size = () => +$('brush').value;
  const placeDot = (x, y) => { const d = size(); dot.style.width = dot.style.height = d + 'px'; dot.style.left = x + 'px'; dot.style.top = y + 'px'; dot.hidden = false; };
  const setCursor = () => {
    const d = size(), pv = $('dotprev');
    pv.style.width = pv.style.height = Math.min(60, d) + 'px';
    $('dotnum').textContent = d + ' px';
    if (img && !over) {   // show the new size on the photo for a moment while the slider moves
      const r = view.getBoundingClientRect(); placeDot(r.width / 2, r.height / 2);
      clearTimeout(flashT); flashT = setTimeout(() => { if (!over) dot.hidden = true; }, 1200);
    } else if (over) { dot.style.width = dot.style.height = d + 'px'; }
  };
  const setSize = v => { $('brush').value = Math.max(6, Math.min(120, v)); setCursor(); };
  setCursor(); dot.hidden = true;
  $('brush').oninput = setCursor;
  $('smaller').onclick = () => setSize(size() - 8);
  $('bigger').onclick = () => setSize(size() + 8);
  document.addEventListener('keydown', e => {
    if (!img || (/input|textarea/i.test(e.target.tagName) && e.target.type !== 'range')) return;
    if (e.key === '[') setSize(size() - 6);
    if (e.key === ']') setSize(size() + 6);
  });
  view.onpointerenter = e => { over = true; const r = view.getBoundingClientRect(); placeDot(e.clientX - r.left, e.clientY - r.top); };
  view.onpointerleave = () => { over = false; dot.hidden = true; };
  view.onpointermove = e => {
    if (!img) return;
    const r = view.getBoundingClientRect(); over = true; placeDot(e.clientX - r.left, e.clientY - r.top);
    if (!painting) return;
    const p = pos(e); dab(last, p); last = p; redraw();
  };
  view.onpointerup = () => { painting = false; };

  const status = t => { $('status').innerHTML = t; };
  const load = async file => {
    if (!file || !file.type.startsWith('image/')) return alert('Please choose a photo (JPG, PNG or WebP).');
    const bmp = await createImageBitmap(file);
    const k = Math.min(1, 2400 / Math.max(bmp.width, bmp.height));    // keep big photos responsive
    img = document.createElement('canvas'); img.width = Math.round(bmp.width * k); img.height = Math.round(bmp.height * k);
    img.getContext('2d').drawImage(bmp, 0, 0, img.width, img.height);
    maskCv = document.createElement('canvas'); maskCv.width = img.width; maskCv.height = img.height;
    view.width = img.width; view.height = img.height; history = []; name = baseName(file.name);
    $('editor').hidden = false; $('drop').hidden = true; $('hint').hidden = false; redraw();
    status('Paint over what you want to remove, then click <b>Remove</b>. Loading the AI model in the background…');
    getSession(p => status(`Paint over what you want to remove. Downloading the AI model (first time only)… ${Math.round(p * 100)}%`))
      .then(() => status('Ready. Paint over what you want to remove, then click <b>Remove</b>.'))
      .catch(e => status('Could not load the AI model: ' + escH(e.message)));
  };
  setupDrop($('drop'), $('file'), fs => load(fs[0]));

  $('clearmask').onclick = () => { maskCv.getContext('2d').clearRect(0, 0, maskCv.width, maskCv.height); redraw(); };
  $('undo').onclick = () => {
    if (!history.length) return;
    img.getContext('2d').clearRect(0, 0, img.width, img.height); img.getContext('2d').drawImage(history.pop(), 0, 0); redraw();
  };
  $('remove').onclick = async () => {
    $('remove').disabled = true;
    try {
      status('Removing… (this takes a few seconds)');
      const snap = document.createElement('canvas'); snap.width = img.width; snap.height = img.height; snap.getContext('2d').drawImage(img, 0, 0);
      const t0 = performance.now();
      const done = await inpaintCanvas(img, maskCv, (i, n) => n > 1 && status(`Removing… part ${i} of ${n}`));
      if (!done) { status('Paint over something first.'); return; }
      history.push(snap); if (history.length > 10) history.shift();
      maskCv.getContext('2d').clearRect(0, 0, maskCv.width, maskCv.height); redraw();
      status(`<span class="ok">Done</span> in ${((performance.now() - t0) / 1000).toFixed(1)} s. Paint more areas to keep cleaning, or download.`);
      track('remove_objects');
    } catch (e) { console.error(e); status('Something went wrong: ' + escH(e.message || e)); }
    finally { $('remove').disabled = false; }
  };
  $('save').onclick = () => img.toBlob(b => { download(b, name + '-clean.jpg'); saveHistory(b, name + '-clean.jpg', 'Remove Objects'); }, 'image/jpeg', 0.95);
  $('another').onclick = () => { $('editor').hidden = true; $('drop').hidden = false; img = null; };

  // Self-test for development: ?selftest=1 fills a hole in a two-colour picture and reports the result.
  if (/[?&]selftest=1/.test(location.search)) (async () => {
    const c = document.createElement('canvas'); c.width = 800; c.height = 600; const x = c.getContext('2d');
    x.fillStyle = '#2060d0'; x.fillRect(0, 0, 400, 600); x.fillStyle = '#30b040'; x.fillRect(400, 0, 400, 600);
    x.fillStyle = '#000'; x.fillRect(150, 250, 100, 100);
    const m = document.createElement('canvas'); m.width = 800; m.height = 600; const mx = m.getContext('2d'); mx.fillStyle = '#f00'; mx.fillRect(150, 250, 100, 100);
    const t0 = performance.now(), rep = [];
    try {
      await getSession();
      rep.push(`inputs=${session.inputNames} outputs=${session.outputNames}`);
      for (const h of [0, 255]) {
        HOLE = h;
        const c2 = document.createElement('canvas'); c2.width = 800; c2.height = 600; c2.getContext('2d').drawImage(c, 0, 0);
        await inpaintCanvas(c2, m);
        const d = c2.getContext('2d').getImageData(170, 270, 60, 60).data; let r = 0, g = 0, b = 0;
        for (let i = 0; i < d.length; i += 4) { r += d[i]; g += d[i + 1]; b += d[i + 2]; }
        const n = d.length / 4; rep.push(`HOLE=${h}: rgb(${Math.round(r / n)},${Math.round(g / n)},${Math.round(b / n)})`);
      }
      $('status').textContent = 'SELFTEST ' + rep.join(' | ') + ` expect≈(32,96,208) ms=${Math.round(performance.now() - t0)}`;
      HOLE = 0;
      // Visual check: a sky with a power line and a pole; remove the line, show before/after.
      const W = 900, H = 500, sc = document.createElement('canvas'); sc.width = W; sc.height = H; const sx = sc.getContext('2d');
      const gr = sx.createLinearGradient(0, 0, 0, H); gr.addColorStop(0, '#5b8fd9'); gr.addColorStop(0.7, '#c9dcf2'); gr.addColorStop(0.7, '#5f8a3a'); gr.addColorStop(1, '#3d6125');
      sx.fillStyle = gr; sx.fillRect(0, 0, W, H);
      for (let i = 0; i < 9000; i++) { sx.fillStyle = `rgba(255,255,255,${Math.random() * 0.06})`; sx.fillRect(Math.random() * W, Math.random() * H, 3, 3); }
      sx.fillStyle = 'rgba(255,255,255,.85)'; [[200, 90, 60], [260, 80, 50], [600, 130, 70], [660, 120, 45]].forEach(([x, y, r]) => { sx.beginPath(); sx.arc(x, y, r, 0, 7); sx.fill(); });
      sx.strokeStyle = '#222'; sx.lineWidth = 5; sx.beginPath(); sx.moveTo(0, 150); sx.quadraticCurveTo(450, 260, 900, 140); sx.stroke();
      const before = document.createElement('canvas'); before.width = W; before.height = H; before.getContext('2d').drawImage(sc, 0, 0);
      const mk = document.createElement('canvas'); mk.width = W; mk.height = H; const mx2 = mk.getContext('2d');
      mx2.strokeStyle = '#f00'; mx2.lineWidth = 16; mx2.beginPath(); mx2.moveTo(0, 150); mx2.quadraticCurveTo(450, 260, 900, 140); mx2.stroke();
      await inpaintCanvas(sc, mk);
      const v = $('view'); v.width = W; v.height = H * 2 + 10; const vx2 = v.getContext('2d');
      vx2.drawImage(before, 0, 0); vx2.drawImage(sc, 0, H + 10);
    } catch (e) { $('status').textContent = 'SELFTEST ERROR ' + rep.join(' | ') + ' ' + (e.stack || e); }
    $('editor').hidden = false;
  })();
}
