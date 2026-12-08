// Resize Image and Add Watermark to Photo — batch, in the browser.
import { setupDrop, download, fmtSize, baseName, track, saveHistory, rememberInputs } from './common.js';
import { decode } from './convert.js';

const $ = id => document.getElementById(id);
const EXT = { 'image/jpeg': 'jpg', 'image/png': 'png', 'image/webp': 'webp' };
const toBlob = (c, type, q) => new Promise(r => c.toBlob(r, type, q));
const isImg = f => f.type.startsWith('image/') || /\.(heic|heif|tif|tiff|avif)$/i.test(f.name);

async function load(file) {
  try { const b = await createImageBitmap(file); const c = document.createElement('canvas'); c.width = b.width; c.height = b.height; c.getContext('2d').drawImage(b, 0, 0); return c; }
  catch { return decode(file); }          // HEIC, TIFF and other formats the browser can't open itself
}
function outType(file) {
  const v = $('fmt').value;
  if (v !== 'keep') return v;
  return EXT[file.type] ? file.type : 'image/jpeg';
}
async function encode(src, w, h, type, q) {
  const c = document.createElement('canvas'); c.width = w; c.height = h;
  const x = c.getContext('2d'); x.imageSmoothingQuality = 'high';
  if (type === 'image/jpeg') { x.fillStyle = '#fff'; x.fillRect(0, 0, w, h); }
  x.drawImage(src, 0, 0, w, h);
  return toBlob(c, type, q);
}
// Highest quality that fits `target` bytes; returns null if even low quality is too big.
async function fit(src, w, h, type, target) {
  if (type === 'image/png') type = 'image/webp';
  let lo = 0.2, hi = 0.95, best = null;
  for (let i = 0; i < 7; i++) { const q = (lo + hi) / 2, b = await encode(src, w, h, type, q); if (b.size <= target) { best = b; lo = q; } else hi = q; }
  return best;
}

function addRow(name, blob, note) {
  const li = document.createElement('li');
  li.innerHTML = `<span class="name"></span><span class="st"></span>`;
  li.querySelector('.name').textContent = name;
  li.querySelector('.st').innerHTML = note;
  const b = document.createElement('button'); b.textContent = 'Download'; b.onclick = () => download(blob, name);
  li.appendChild(b); $('list').appendChild(li);
}
async function finishBatch(out, zipName, label) {
  if (out.length > 1) {
    const { makeZip } = await import('./pdftools.js');
    const z = await makeZip(out); addRow(zipName, z, `<b>${out.length} files</b>`);
  }
  out.forEach(o => saveHistory(o.blob, o.name, label));
}

// ---------------- Resize ----------------
export function initResize() {
  const unit = () => $('unit').value;
  const sync = () => {
    $('dpiwrap').hidden = !['cm', 'in'].includes(unit());
    $('sizewrap').hidden = unit() === 'pct';
    $('pctwrap').hidden = unit() !== 'pct';
  };
  $('unit').onchange = sync; sync();
  let first = null;   // aspect ratio of the first image, for the lock
  const ratio = () => first ? first.h / first.w : null;
  $('w').oninput = () => { if ($('lock').checked && ratio() && $('w').value) $('h').value = +(($('w').value * ratio()).toFixed(2)); };
  $('h').oninput = () => { if ($('lock').checked && ratio() && $('h').value) $('w').value = +(($('h').value / ratio()).toFixed(2)); };
  rememberInputs('resize', ['unit', 'fmt', 'dpi', 'target']);

  const px = (v, dpi) => unit() === 'cm' ? v / 2.54 * dpi : unit() === 'in' ? v * dpi : v;
  setupDrop($('drop'), $('file'), async files => {
    files = files.filter(isImg); if (!files.length) return alert('Please choose images.');
    $('work').hidden = false; $('list').innerHTML = '';
    const out = [];
    for (const f of files) {
      try {
        const src = await load(f);
        if (!first) { first = { w: src.width, h: src.height }; if (!$('w').value && !$('h').value && unit() === 'px') { $('w').value = src.width; $('h').value = src.height; } }
        const dpi = +$('dpi').value || 300;
        let w, h;
        if (unit() === 'pct') { const k = (+$('pct').value || 100) / 100; w = src.width * k; h = src.height * k; }
        else {
          const W = +$('w').value, Hh = +$('h').value;
          w = W ? px(W, dpi) : 0; h = Hh ? px(Hh, dpi) : 0;
          if (w && !h) h = w * src.height / src.width;
          if (h && !w) w = h * src.width / src.height;
          if (!w && !h) { w = src.width; h = src.height; }
          if ($('lock').checked && W && Hh) {                          // keep the picture's shape: fit inside W×H
            const k = Math.min(w / src.width, h / src.height); w = src.width * k; h = src.height * k;
          }
        }
        w = Math.max(1, Math.round(w)); h = Math.max(1, Math.round(h));
        const type = outType(f), target = +$('target').value;
        let blob = target ? await fit(src, w, h, type, target) : await encode(src, w, h, type, 0.92);
        let note = `${src.width}×${src.height} → <b>${w}×${h}</b> px`;
        if (target && !blob) { blob = await encode(src, w, h, type === 'image/png' ? 'image/webp' : type, 0.2); note += ` · could not reach ${fmtSize(target)}`; }
        const name = `${baseName(f.name)}-${w}x${h}.${EXT[blob.type] || 'jpg'}`;
        note += ` · ${fmtSize(blob.size)}`;
        addRow(name, blob, note); out.push({ blob, name });
      } catch (e) { console.error(e); addRow(f.name, new Blob(), 'Failed: ' + (e.message || e)); }
    }
    $('status').innerHTML = `<span class="ok">Done!</span> ${out.length} image(s) resized.`;
    if (out.length === 1) download(out[0].blob, out[0].name);
    await finishBatch(out, 'resized-images.zip', 'Resize image');
    track('resize_image', { unit: unit(), files: out.length });
  });
}

// ---------------- Watermark ----------------
function drawWatermark(c, o) {
  const x = c.getContext('2d'), W = c.width, H = c.height;
  const size = Math.max(10, Math.round(Math.min(W, H) * o.size));
  x.save();
  x.globalAlpha = o.opacity;
  x.fillStyle = o.color;
  x.font = `bold ${size}px system-ui, -apple-system, "Segoe UI", "Noto Sans", "PingFang SC", "Microsoft YaHei", sans-serif`;
  x.textBaseline = 'middle';
  const tw = x.measureText(o.text).width;
  // A thin contrasting outline keeps the mark readable on light and dark photos.
  x.lineWidth = Math.max(1, size / 18); x.strokeStyle = o.color.toLowerCase() === '#ffffff' ? 'rgba(0,0,0,.35)' : 'rgba(255,255,255,.35)';
  const put = (px, py, rot) => { x.save(); x.translate(px, py); x.rotate(rot); x.strokeText(o.text, -tw / 2, 0); x.fillText(o.text, -tw / 2, 0); x.restore(); };
  if (o.pos === 'tile') {
    const stepX = tw + size * 2.5, stepY = size * 4.5, rot = -Math.PI / 6;
    for (let yy = -H; yy < H * 2; yy += stepY) for (let xx = -W; xx < W * 2; xx += stepX) put(xx + ((yy / stepY) % 2 ? stepX / 2 : 0), yy, rot);
  } else if (o.pos === 'center') put(W / 2, H / 2, o.diag ? -Math.atan2(H, W) : 0);
  else {
    const m = size * 0.9, px = o.pos.endsWith('right') ? W - m - tw / 2 : m + tw / 2, py = o.pos.startsWith('top') ? m + size / 2 : H - m - size / 2;
    put(px, py, 0);
  }
  x.restore();
}
export function initWatermark() {
  rememberInputs('wmphoto', ['wtext', 'wcolor', 'wsize', 'wop', 'wpos', 'fmt']);
  let preview = null;
  const opts = () => ({ text: $('wtext').value || '©', color: $('wcolor').value, size: +$('wsize').value, opacity: +$('wop').value, pos: $('wpos').value, diag: true });
  const redraw = () => {
    if (!preview) return;
    const v = $('preview'); v.width = preview.width; v.height = preview.height;
    v.getContext('2d').drawImage(preview, 0, 0); drawWatermark(v, opts());
  };
  ['wtext', 'wcolor', 'wsize', 'wop', 'wpos'].forEach(id => { $(id).addEventListener('input', redraw); $(id).addEventListener('change', redraw); });
  let files = [];
  setupDrop($('drop'), $('file'), async fs => {
    fs = fs.filter(isImg); if (!fs.length) return alert('Please choose images.');
    files = fs; $('work').hidden = false; $('list').innerHTML = '';
    const src = await load(fs[0]);
    const k = Math.min(1, 1200 / Math.max(src.width, src.height));
    preview = document.createElement('canvas'); preview.width = Math.round(src.width * k); preview.height = Math.round(src.height * k);
    preview.getContext('2d').drawImage(src, 0, 0, preview.width, preview.height);
    redraw();
    $('status').innerHTML = `${fs.length} photo(s) ready. Adjust the watermark, then click <b>Apply &amp; download</b>.`;
  });
  $('apply').onclick = async () => {
    if (!files.length) return;
    $('apply').disabled = true; $('list').innerHTML = '';
    const out = [];
    for (const [i, f] of files.entries()) {
      $('status').textContent = `Watermarking ${i + 1} of ${files.length}…`;
      try {
        const c = await load(f); drawWatermark(c, opts());
        const type = outType(f), blob = await toBlob(c, type, 0.92);
        const name = `${baseName(f.name)}-watermarked.${EXT[type]}`;
        addRow(name, blob, fmtSize(blob.size)); out.push({ blob, name });
      } catch (e) { console.error(e); addRow(f.name, new Blob(), 'Failed: ' + (e.message || e)); }
    }
    if (out.length === 1) download(out[0].blob, out[0].name);
    await finishBatch(out, 'watermarked-photos.zip', 'Watermark photo');
    $('status').innerHTML = `<span class="ok">Done!</span> ${out.length} photo(s) watermarked.`;
    track('watermark_photo', { files: out.length, pos: $('wpos').value });
    $('apply').disabled = false;
  };
}
