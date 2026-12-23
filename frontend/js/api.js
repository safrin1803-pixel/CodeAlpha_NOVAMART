/* NOVAMART API Client — Works both unified (port 8080) and split (frontend:5500 + backend:8080) */
const API_BASE = (() => {
  if (typeof window.NOVAMART_API_BASE === 'string') return window.NOVAMART_API_BASE.replace(/\/$/, '');
  const port = window.location.port;
  const proto = window.location.protocol;
  if (proto === 'file:' || (port && port !== '8080' && port !== '8000')) {
    const host = window.location.hostname || '127.0.0.1';
    return `http://${host}:8080`;
  }
  return '';
})();

let _cachedCsrfToken = null;

function mediaUrl(path) {
  if (!path) return '';
  if (/^https?:\/\//i.test(path) || path.startsWith('data:')) return path;
  if (path.startsWith('/media/') && API_BASE) return `${API_BASE}${path}`;
  return path;
}

function getCookie(name) {
  const match = document.cookie.match(new RegExp('(^|;\\s*)' + name + '=([^;]*)'));
  return match ? decodeURIComponent(match[2]) : null;
}

async function ensureCsrf(force = false) {
  if (!force) {
    const fromCookie = getCookie('csrftoken');
    if (fromCookie) return fromCookie;
    if (_cachedCsrfToken) return _cachedCsrfToken;
  }
  try {
    const res = await fetch(`${API_BASE}/api/auth/csrf/`, { credentials: 'include' });
    const data = await res.json();
    _cachedCsrfToken = data.csrfToken || '';
  } catch {}
  return _cachedCsrfToken || '';
}

async function api(url, options = {}) {
  const method = (options.method || 'GET').toUpperCase();
  const isFormData = options.body instanceof FormData;
  const headers = { ...(options.headers || {}) };
  if (!isFormData && !headers['Content-Type']) {
    headers['Content-Type'] = 'application/json';
  }
  if (!['GET', 'HEAD', 'OPTIONS'].includes(method)) {
    headers['X-CSRFToken'] = await ensureCsrf();
  }
  const resp = await fetch(`${API_BASE}${url}`, {
    credentials: 'include',
    ...options,
    method,
    headers,
  });
  // Django rotates the CSRF token on login/register/logout — refresh cache immediately
  if (resp.ok && /^\/api\/auth\/(login|register|logout)\//.test(url)) {
    _cachedCsrfToken = null;
    await ensureCsrf(true);
  }
  const text = await resp.text();
  let data = {};
  try { data = text ? JSON.parse(text) : {}; } catch { data = { raw: text }; }
  if (!resp.ok) {
    let message = data.error || data.detail;
    if (!message && data.errors) {
      const firstKey = Object.keys(data.errors)[0];
      const val = data.errors[firstKey];
      message = Array.isArray(val) ? `${firstKey}: ${val[0]}` : String(val);
    }
    const err = new Error(message || `Request failed (${resp.status})`);
    err.status = resp.status;
    err.data = data;
    throw err;
  }
  return data;
}

function money(val) {
  const n = Number(val) || 0;
  return '₹' + n.toLocaleString('en-IN', { maximumFractionDigits: n % 1 === 0 ? 0 : 2 });
}

function esc(str) {
  return String(str ?? '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}

function stars(r) {
  const n = Math.round(Number(r) || 0);
  return '★'.repeat(Math.max(0, Math.min(5, n))) + '☆'.repeat(Math.max(0, 5 - n));
}

function fmtDate(iso) {
  if (!iso) return '—';
  const d = new Date(iso);
  return Number.isNaN(d.getTime()) ? iso : d.toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' });
}

function toast(msg, type = 'info') {
  let wrap = document.getElementById('toast-wrap');
  if (!wrap) {
    wrap = document.createElement('div');
    wrap.id = 'toast-wrap';
    wrap.className = 'toast-wrap';
    document.body.appendChild(wrap);
  }
  const el = document.createElement('div');
  el.className = `toast ${type}`;
  el.textContent = msg;
  wrap.appendChild(el);
  setTimeout(() => {
    el.style.opacity = '0';
    el.style.transform = 'translateX(20px)';
    el.style.transition = 'all 0.2s ease';
    setTimeout(() => el.remove(), 220);
  }, 3200);
}
