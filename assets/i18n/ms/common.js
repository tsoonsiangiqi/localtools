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
export function rememberInputs(page, ids) {
  ids.forEach(id => {
    const el = document.getElementById(id);
    if (!el) return;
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
window.addEventListener('beforeinstallprompt', e => {
  e.preventDefault(); installEvt = e;
  document.querySelectorAll('[data-install]').forEach(b => b.hidden = false);
});
document.addEventListener('click', async e => {
  if (e.target.closest('[data-install]') && installEvt) { installEvt.prompt(); installEvt = null; }
});
