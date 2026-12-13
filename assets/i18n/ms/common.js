// Shared helpers: drag & drop, downloads, local history, settings, tool chaining, PWA.
import { pfTrack } from '../../analytics.js';

export function setupDrop(el, input, onFiles) {
  el.addEventListener('click', () => input.click());
  input.addEventListener('change', () => { if (input.files.length) onFiles([...input.files]); input.value = ''; });
  ['dragenter', 'dragover'].forEach(e => el.addEventListener(e, ev => { ev.preventDefault(); el.classList.add('over'); }));
  ['dragleave', 'drop'].forEach(e => el.addEventListener(e, ev => { ev.preventDefault(); el.classList.remove('over'); }));
  el.addEventListener('drop', ev => { const f = [...ev.dataTransfer.files]; if (f.length) onFiles(f); });
  window.addEventListener('paste', ev => {
    const f = [...(ev.clipboardData?.files || [])];
    if (f.length) onFiles(f);
  });
  // Pick up a file handed over from another tool ("Next step" buttons).
  takeHandoff().then(f => { if (f) onFiles([f]); });
}

export function download(blob, filename) {
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = filename;
  pfTrack('file_download', { file_extension: (filename.split('.').pop() || '').toLowerCase(), page: location.pathname });
  document.body.appendChild(a);
  a.click();
  a.remove();
  setTimeout(() => URL.revokeObjectURL(a.href), 4000);
}

export function fmtSize(b) {
  if (b < 1024) return b + ' B';
  if (b < 1048576) return (b / 1024).toFixed(1) + ' KB';
  return (b / 1048576).toFixed(2) + ' MB';
}

export function baseName(name) { return name.replace(/\.[^.]+$/, ''); }

// ---------- usage + recent tools ----------
export function track(tool, params = {}) {
  pfTrack('tool_use', { tool, ...params });
  try {
    const k = 'use_' + tool + '_' + new Date().toISOString().slice(0, 10);
    const n = (+localStorage.getItem(k) || 0) + 1;
    localStorage.setItem(k, n);
    const total = (+localStorage.getItem('uses_total') || 0) + 1;
    localStorage.setItem('uses_total', total);
    const recent = JSON.parse(localStorage.getItem('recent_tools') || '[]').filter(t => t !== location.pathname.split('/').pop());
    recent.unshift(location.pathname.split('/').pop());
    localStorage.setItem('recent_tools', JSON.stringify(recent.slice(0, 4)));
    return total;
  } catch { return 0; }
}

// ---------- remembered settings ----------
// Landing pages (e.g. "compress PDF to 200 KB") set window.PF_PRESET = {elementId: value}; those win over saved settings.
const PRESET = (typeof window !== 'undefined' && window.PF_PRESET) || {};
function applyPreset() {
  for (const [id, v] of Object.entries(PRESET)) {
    const el = document.getElementById(id); if (!el) continue;
    if (el.tagName === 'SELECT' && ![...el.options].some(o => o.value === String(v)) && /^\d+$/.test(String(v))) {
      const n = +v, o = new Option(n >= 1048576 ? (n / 1048576) + ' MB' : Math.round(n / 1024) + ' KB', String(v));  // size limit not in the list yet
      const after = [...el.options].find(x => +x.value > n && +x.value > 0);
      el.insertBefore(o, after || null);
    }
    if (el.type === 'checkbox') el.checked = !!v; else el.value = v;
    el.dispatchEvent(new Event('input')); el.dispatchEvent(new Event('change'));
  }
}
if (typeof document !== 'undefined') { if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', applyPreset); else applyPreset(); }

export function rememberInputs(page, ids) {
  ids.forEach(id => {
    const el = document.getElementById(id);
    if (!el || id in PRESET) return;
    try {
      const v = localStorage.getItem('set_' + page + '_' + id);
      if (v !== null) { el.value = v; el.dispatchEvent(new Event('input')); }
    } catch {}
    el.addEventListener('change', () => { try { localStorage.setItem('set_' + page + '_' + id, el.value); } catch {} });
  });
}

// ---------- IndexedDB: local history ("My Files") + handoff ----------
function db() {
  return new Promise((res, rej) => {
    const r = indexedDB.open('localtools', 1);
    r.onupgradeneeded = () => {
      r.result.createObjectStore('files', { keyPath: 'id', autoIncrement: true });
      r.result.createObjectStore('kv');
    };
    r.onsuccess = () => res(r.result);
    r.onerror = () => rej(r.error);
  });
}
function tx(store, mode, fn) {
  return db().then(d => new Promise((res, rej) => {
    const t = d.transaction(store, mode);
    const out = fn(t.objectStore(store));
    t.oncomplete = () => res(out && out.result !== undefined ? out.result : out);
    t.onerror = () => rej(t.error);
  }));
}

const HISTORY_MAX = 30;
export async function saveHistory(blob, name, tool) {
  try {
    await tx('files', 'readwrite', s => s.add({ blob, name, tool, size: blob.size, type: blob.type, date: Date.now() }));
    const all = await listHistory();
    for (const f of all.slice(HISTORY_MAX)) await deleteHistory(f.id);
  } catch (e) { console.warn('history', e); }
}
export async function listHistory() {
  const all = await tx('files', 'readonly', s => s.getAll());
  return (all || []).sort((a, b) => b.date - a.date);
}
export function deleteHistory(id) { return tx('files', 'readwrite', s => s.delete(id)); }
export function clearHistory() { return tx('files', 'readwrite', s => s.clear()); }

// Send a result to another tool page.
export async function handoff(blob, name, page) {
  await tx('kv', 'readwrite', s => s.put({ blob, name, t: Date.now() }, 'handoff'));
  location.href = page + '?from=handoff';
}
async function takeHandoff() {
  if (!location.search.includes('from=handoff')) return null;
  try {
    const v = await tx('kv', 'readonly', s => s.get('handoff'));
    await tx('kv', 'readwrite', s => s.delete('handoff'));
    history.replaceState(null, '', location.pathname);
    if (!v || Date.now() - v.t > 10 * 60 * 1000) return null;
    return new File([v.blob], v.name, { type: v.blob.type });
  } catch { return null; }
}

// Render "Next step" chain buttons into a container.
export function nextSteps(container, getBlob, getName, steps) {
  container.innerHTML = '<span style="color:var(--muted);font-size:14px">Langkah seterusnya:</span> ';
  steps.forEach(([label, page]) => {
    const b = document.createElement('button');
    b.className = 'btn ghost small'; b.textContent = label;
    b.onclick = () => { const blob = getBlob(); if (blob) handoff(blob, getName(), page); };
    container.appendChild(b);
  });
}

// ---------- PWA ----------
if ('serviceWorker' in navigator && location.protocol !== 'file:') {
  navigator.serviceWorker.register('sw.js').catch(() => {});
}
let installEvt = null;
// Hide "Install" inside the installed app (any app display mode), and in the browser once installed.
const APP_MODES = ['standalone', 'fullscreen', 'minimal-ui', 'window-controls-overlay'];
const inApp = () => APP_MODES.some(m => matchMedia(`(display-mode: ${m})`).matches) || navigator.standalone === true ||
  document.referrer.startsWith('android-app://') || /[?&]source=pwa\b/.test(location.search);
const appKey = () => 'pf-installed:' + (document.querySelector('link[rel=manifest]')?.getAttribute('href') || 'manifest.json');
if (inApp()) { try { sessionStorage.setItem('pf-app', '1'); localStorage.setItem(appKey(), '1'); } catch {} }
const isInstalled = () => { try { return inApp() || sessionStorage.getItem('pf-app') === '1' || localStorage.getItem(appKey()) === '1'; } catch { return inApp(); } };
function showInstallButtons(show) { document.querySelectorAll('[data-install]').forEach(b => b.hidden = !show || isInstalled()); }
window.addEventListener('beforeinstallprompt', e => {
  e.preventDefault(); installEvt = e;
  try { localStorage.removeItem(appKey()); } catch {}  // the browser offers install again, so it was uninstalled
  showInstallButtons(true);
});
window.addEventListener('appinstalled', () => { installEvt = null; try { localStorage.setItem(appKey(), '1'); } catch {} showInstallButtons(false); window.pfTrack?.('app_installed', { page: location.pathname }); });
APP_MODES.forEach(m => matchMedia(`(display-mode: ${m})`).addEventListener?.('change', () => showInstallButtons(!inApp())));
document.addEventListener('DOMContentLoaded', () => showInstallButtons(true));
if (document.readyState !== 'loading') showInstallButtons(true);

function installHelp() {
  const ua = navigator.userAgent;
  const ios = /iPhone|iPad|iPod/.test(ua) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
  const safari = /^((?!chrome|android|crios|fxios|edg).)*safari/i.test(ua);
  const firefox = /firefox|fxios/i.test(ua);
  let steps;
  if (ios) steps = ['Tap the Share button (square with an arrow).', 'Choose “Add to Home Screen”.', 'Tap “Add”.'];
  else if (safari) steps = ['In the menu bar, choose File.', 'Click “Add to Dock”.', 'Click “Add”.'];
  else if (firefox) steps = ['Firefox desktop cannot install web apps.', 'Open this page in Chrome or Edge, then click Install app again.'];
  else steps = ['Open the browser menu (⋮ at the top right).', 'Choose “Cast, save and share” → “Install page as app”, or look for the install icon in the address bar.', 'Click “Install”.'];
  const m = document.createElement('div'); m.className = 'pf-modal';
  m.innerHTML = '<div><h3>Install PDFfoto</h3><p>Use it like an app, even offline:</p><ol>' + steps.map(x => '<li>' + x + '</li>').join('') +
    '</ol><p style="text-align:right;margin:0"><button class="btn small">OK</button></p></div>';
  m.onclick = e => { if (e.target === m || e.target.tagName === 'BUTTON') m.remove(); };
  document.body.appendChild(m);
}
document.addEventListener('click', async e => {
  if (!e.target.closest('[data-install]')) return;
  window.pfTrack?.('install_click', { page: location.pathname });
  if (installEvt) {
    const ev = installEvt; installEvt = null;
    ev.prompt();
    try { const r = await ev.userChoice; if (r.outcome === 'accepted') showInstallButtons(false); } catch {}
  } else installHelp();
});
// Close dropdown menus when clicking elsewhere or pressing Escape.
document.addEventListener('click', e => {
  document.querySelectorAll('details.menu[open]').forEach(d => { if (!d.contains(e.target)) d.open = false; });
});
document.addEventListener('keydown', e => { if (e.key === 'Escape') document.querySelectorAll('details.menu[open]').forEach(d => d.open = false); });
