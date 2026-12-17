// Google Analytics 4 with Consent Mode v2.
// Visitors in the EEA / UK / Switzerland are asked first; elsewhere analytics runs by default.
// Set GA_ID to your Measurement ID (G-XXXXXXXXXX). While empty, nothing is loaded.
// Only the live site reports to GA, so previews and local copies don't pollute the data.
const GA_ID = /(^|\.)pdffoto\.com$/.test(location.hostname) ? 'G-JM39ERBK8D' : '';

const EEA = /^(Europe\/|Atlantic\/(Reykjavik|Canary|Madeira|Azores|Faroe))/;
const tz = (() => { try { return Intl.DateTimeFormat().resolvedOptions().timeZone || ''; } catch { return ''; } })();
const needsConsent = EEA.test(tz);
const KEY = 'pf_consent';
const stored = (() => { try { return localStorage.getItem(KEY); } catch { return null; } })();

window.dataLayer = window.dataLayer || [];
function gtag() { dataLayer.push(arguments); }
window.gtag = window.gtag || gtag;

if (GA_ID) {
  const granted = stored === 'granted' || (!needsConsent && stored !== 'denied');
  const adOK = !needsConsent && stored !== 'denied';
  gtag('consent', 'default', {
    // Ads: outside the EEA/UK/CH personalised ads are allowed by default (disclosed in the privacy policy,
    // opt-out via Google Ads Settings). Inside, they stay denied until consent (AdSense Privacy & messaging).
    ad_storage: adOK ? 'granted' : 'denied', ad_user_data: adOK ? 'granted' : 'denied', ad_personalization: adOK ? 'granted' : 'denied',
    analytics_storage: granted ? 'granted' : 'denied', wait_for_update: 500,
  });
  gtag('js', new Date());
  // Owner's own visits: open any page once with ?pf_internal=1 on each device/browser (?pf_internal=0 to undo).
  // They are tagged traffic_type=internal and removed by the "Internal Traffic" data filter in GA.
  const q = new URLSearchParams(location.search).get('pf_internal');
  try { if (q === '1') localStorage.setItem('pf_internal', '1'); if (q === '0') localStorage.removeItem('pf_internal'); } catch {}
  const internal = (() => { try { return localStorage.getItem('pf_internal') === '1'; } catch { return false; } })();
  gtag('config', GA_ID, internal ? { anonymize_ip: true, traffic_type: 'internal' } : { anonymize_ip: true });
  const s = document.createElement('script'); s.async = true;
  s.src = 'https://www.googletagmanager.com/gtag/js?id=' + GA_ID;
  document.head.appendChild(s);
  if (needsConsent && !stored) document.addEventListener('DOMContentLoaded', banner);
}

function banner() {
  const b = document.createElement('div');
  b.setAttribute('role', 'dialog');
  b.style.cssText = 'position:fixed;left:16px;right:16px;bottom:16px;max-width:560px;margin:auto;background:#fff;border:1px solid #e4e7ec;border-radius:14px;box-shadow:0 10px 30px rgba(0,0,0,.12);padding:16px;z-index:9999;font-size:14px';
  b.innerHTML = 'We use Google Analytics to see which tools are used, so we can improve them. Your files are never collected. <a href="privacy.html">Privacy</a>' +
    '<div style="margin-top:10px;display:flex;gap:8px;justify-content:flex-end"><button class="btn ghost small" data-c="denied">Decline</button><button class="btn small" data-c="granted">Accept</button></div>';
  b.onclick = e => {
    const c = e.target.dataset.c; if (!c) return;
    try { localStorage.setItem(KEY, c); } catch {}
    gtag('consent', 'update', { analytics_storage: c });
    b.remove();
  };
  document.body.appendChild(b);
}

// Custom events: which tool, which country/document, which format.
export function pfTrack(name, params = {}) {
  if (GA_ID) gtag('event', name, params);
}
window.pfTrack = pfTrack;
