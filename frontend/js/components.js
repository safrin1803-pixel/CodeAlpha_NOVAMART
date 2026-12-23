/* NOVAMART Shared UI Shell — Navbar, Smart Search, AI Assistant, Compare Bar, Footer */

const COMPARE_KEY = 'novamart_compare_ids';
const SEARCH_HIST_KEY = 'novamart_search_history';

window.NM = {
  user: null,
  cart: { items: [], item_count: 0, total_amount: '0.00' },
  wishlistIds: new Set(),
  ready: null,
};

function getCompareIds() {
  try { return JSON.parse(localStorage.getItem(COMPARE_KEY) || '[]'); } catch { return []; }
}
function setCompareIds(ids) {
  localStorage.setItem(COMPARE_KEY, JSON.stringify(ids.slice(0, 4)));
  renderCompareBar();
}
function toggleCompare(productId) {
  let ids = getCompareIds();
  if (ids.includes(productId)) {
    ids = ids.filter((x) => x !== productId);
    toast('Removed from comparison.');
  } else {
    if (ids.length >= 4) { toast('Compare up to 4 products at a time.', 'error'); return; }
    ids.push(productId);
    toast('Added to product comparison!', 'success');
  }
  setCompareIds(ids);
  document.querySelectorAll(`[data-compare-id="${productId}"]`).forEach((btn) => {
    btn.classList.toggle('active', ids.includes(productId));
  });
}

function renderCompareBar() {
  const bar = document.getElementById('compare-bar');
  if (!bar) return;
  const ids = getCompareIds();
  if (ids.length === 0) { bar.classList.remove('show'); return; }
  bar.classList.add('show');
  bar.querySelector('#compare-count-txt').textContent = `${ids.length} item${ids.length > 1 ? 's' : ''} ready to compare`;
  bar.querySelector('#compare-go-link').href = `/compare.html?ids=${ids.join(',')}`;
}

function pushSearchHistory(q) {
  if (!q || q.length < 2) return;
  try {
    let hist = JSON.parse(localStorage.getItem(SEARCH_HIST_KEY) || '[]');
    hist = [q, ...hist.filter((x) => x.toLowerCase() !== q.toLowerCase())].slice(0, 5);
    localStorage.setItem(SEARCH_HIST_KEY, JSON.stringify(hist));
  } catch {}
}

function getNavbarHtml(active) {
  return `
    <div class="promo-bar">
      Complimentary express shipping above <strong>₹2,999</strong> · Codes: <strong>NOVA10</strong> (10% off) · <strong>SAVE500</strong> · <strong>TECH15</strong>
    </div>
    <header class="navbar" id="nm-navbar">
      <div class="container nav-inner">
        <a href="/index.html" class="brand">
          <span class="brand-icon">N</span>
          <span>NOVAMART</span>
        </a>

        <nav aria-label="Primary navigation">
          <ul class="nav-links" id="nav-links">
            <li><a href="/index.html" class="${active === 'home' ? 'active' : ''}">Home</a></li>
            <li><a href="/products.html" class="${active === 'products' ? 'active' : ''}">Shop</a></li>
            <li><a href="/products.html?on_sale=1">Deals</a></li>
            <li><a href="/compare.html" class="${active === 'compare' ? 'active' : ''}">Compare</a></li>
            <li><a href="/orders.html" class="${active === 'orders' ? 'active' : ''}">Orders</a></li>
            <li id="admin-nav-li" class="hidden"><a href="/admin-dashboard.html" class="${active === 'admin' ? 'active' : ''}" style="color:var(--violet);font-weight:700;">Admin</a></li>
          </ul>
        </nav>

        <div class="nav-search" id="nav-search-box">
          <i data-lucide="search" class="search-icon"></i>
          <input type="search" id="smart-search-input" placeholder="Search products, brands, categories..." autocomplete="off" aria-label="Search products">
          <div class="search-dropdown" id="smart-search-dd"></div>
        </div>

        <div class="nav-actions">
          <a href="/wishlist.html" class="icon-btn" title="Wishlist" aria-label="Wishlist">
            <i data-lucide="heart"></i>
            <span class="badge-count empty" id="nav-wish-badge">0</span>
          </a>
          <a href="/cart.html" class="icon-btn" title="Shopping Cart" aria-label="Shopping Cart">
            <i data-lucide="shopping-bag"></i>
            <span class="badge-count empty" id="nav-cart-badge">0</span>
          </a>
          <div id="nav-user-slot">
            <a href="/login.html" class="btn btn-outline btn-sm">Sign In</a>
          </div>
          <button class="icon-btn mobile-toggle" id="mobile-nav-btn" aria-label="Menu">
            <i data-lucide="menu"></i>
          </button>
        </div>
      </div>
    </header>
  `;
}

function getFooterHtml() {
  return `
    <footer class="footer">
      <div class="container">
        <div class="footer-grid">
          <div>
            <a href="/index.html" class="brand">
              <span class="brand-icon">N</span>
              <span>NOVAMART</span>
            </a>
            <p style="font-size:0.86rem;color:#94A3B8;max-width:300px;line-height:1.6;">
              Curated electronics, workspace gear, ambient lighting, wearables, and everyday carry — thoughtfully selected for quality and durability.
            </p>
          </div>
          <div>
            <h5>Marketplace</h5>
            <ul>
              <li><a href="/products.html">All Products</a></li>
              <li><a href="/products.html?category=audio">Audio</a></li>
              <li><a href="/products.html?category=workspace">Workspace</a></li>
              <li><a href="/products.html?category=wearables">Wearables</a></li>
              <li><a href="/products.html?category=computing">Computing</a></li>
            </ul>
          </div>
          <div>
            <h5>Customer Care</h5>
            <ul>
              <li><a href="/orders.html">Track Orders</a></li>
              <li><a href="/wishlist.html">Saved Wishlist</a></li>
              <li><a href="/compare.html">Compare Matrix</a></li>
              <li><a href="/profile.html">Account &amp; Addresses</a></li>
            </ul>
          </div>
          <div>
            <h5>Account</h5>
            <ul>
              <li><a href="/login.html">Sign In</a></li>
              <li><a href="/register.html">Create Account</a></li>
              <li><a href="/orders.html">Order Tracking</a></li>
              <li><a href="/admin-dashboard.html">Store Admin</a></li>
            </ul>
          </div>
        </div>
        <div class="footer-bottom">
          <span>© ${new Date().getFullYear()} NOVAMART. All rights reserved.</span>
          <span>Free express shipping over ₹2,999 · 30-day returns</span>
        </div>
      </div>
    </footer>

    <!-- Floating Compare Tray -->
    <div class="compare-bar" id="compare-bar">
      <span id="compare-count-txt" style="font-size:0.84rem;font-weight:600;">0 items</span>
      <a href="/compare.html" id="compare-go-link" class="btn btn-violet btn-sm">Compare Now</a>
      <button type="button" onclick="setCompareIds([])" style="color:#CBD5E1;font-size:0.78rem;text-decoration:underline;">Clear</button>
    </div>

    <!-- Shopping Assistant Widget -->
    <button class="assistant-fab" id="assistant-fab" type="button" aria-label="Open Shopping Help">
      <i data-lucide="message-circle"></i>
      <span>Need Help?</span>
    </button>
    <div class="assistant-panel" id="assistant-panel" role="dialog" aria-label="NOVAMART Shopping Help">
      <div class="assistant-head">
        <div>
          <strong>Nova Concierge</strong>
          <small>Find products, specs &amp; order help</small>
        </div>
        <button type="button" id="assistant-close" style="color:#fff;font-size:1.1rem;" aria-label="Close assistant">✕</button>
      </div>
      <div class="assistant-body" id="assistant-body">
        <div class="chat-msg bot">Hi! I'm <strong>Nova</strong>. Ask me anything like <em>"headphones under ₹15,000"</em>, <em>"best laptop specs"</em>, or <em>"active coupon codes"</em>.</div>
      </div>
      <div class="chat-quick-prompts">
        <button type="button" class="quick-chip" data-q="audio under 12000">Audio &lt; ₹12k</button>
        <button type="button" class="quick-chip" data-q="smartwatch recommendations">Smartwatches</button>
        <button type="button" class="quick-chip" data-q="coupon codes">Offers &amp; Coupons</button>
        <button type="button" class="quick-chip" data-q="track my order">Track Order</button>
      </div>
      <form class="assistant-form" id="assistant-form">
        <input type="text" id="assistant-input" placeholder="Ask Nova for recommendations..." autocomplete="off">
        <button type="submit" class="btn btn-violet btn-sm">Send</button>
      </form>
    </div>
  `;
}

function buildProductCard(p) {
  const wishlisted = window.NM.wishlistIds.has(p.id);
  const compared = getCompareIds().includes(p.id);
  const hasDisc = p.discount_percent > 0;
  return `
    <article class="product-card">
      <div class="p-media">
        <div class="p-badges">
          ${hasDisc ? `<span class="tag tag-sale">-${p.discount_percent}%</span>` : ''}
          ${p.is_new_arrival ? `<span class="tag tag-new">New</span>` : ''}
          ${!p.is_new_arrival && p.is_trending ? `<span class="tag tag-trend">Trending</span>` : ''}
          ${p.stock === 0 ? `<span class="tag tag-low">Out of Stock</span>` : (p.stock <= p.low_stock_threshold ? `<span class="tag tag-low">Only ${p.stock} left</span>` : '')}
        </div>
        <div class="p-actions-float">
          <button type="button" class="float-circle ${wishlisted ? 'active' : ''}" data-wish-id="${p.id}" onclick="handleWishlistToggle(${p.id}, this)" title="Save to wishlist" aria-label="Wishlist">
            <i data-lucide="heart"></i>
          </button>
          <button type="button" class="float-circle ${compared ? 'active' : ''}" data-compare-id="${p.id}" onclick="toggleCompare(${p.id})" title="Compare product" aria-label="Compare">
            <i data-lucide="git-compare-arrows"></i>
          </button>
        </div>
        <a href="/product-details.html?slug=${encodeURIComponent(p.slug)}">
          <img src="${esc(mediaUrl(p.image_url))}" alt="${esc(p.name)}" loading="lazy">
        </a>
      </div>
      <div class="p-body">
        <div class="p-meta-row">
          <span class="p-brand">${esc(p.brand_name)}</span>
          <span class="p-rating"><span class="star">★</span> ${Number(p.rating).toFixed(1)}</span>
        </div>
        <a href="/product-details.html?slug=${encodeURIComponent(p.slug)}" class="p-title">${esc(p.name)}</a>
        <div class="p-price-row tabular">
          <span class="p-price">${money(p.effective_price)}</span>
          ${hasDisc ? `<span class="p-old">${money(p.price)}</span>` : ''}
        </div>
        <button type="button" class="p-add-btn" onclick="quickAddToCart(${p.id}, this)" ${p.stock <= 0 ? 'disabled' : ''}>
          ${p.stock <= 0 ? 'Out of Stock' : (window.NM.user ? 'Add to Cart' : 'Sign in to Add')}
        </button>
      </div>
    </article>
  `;
}

async function quickAddToCart(productId, btn) {
  if (!window.NM.user) {
    toast('Please sign in to add items to your cart.', 'error');
    const next = encodeURIComponent(window.location.pathname + window.location.search);
    setTimeout(() => { window.location.href = `/login.html?next=${next}`; }, 700);
    return;
  }
  if (btn) btn.disabled = true;
  try {
    const res = await api('/api/cart/items/', {
      method: 'POST',
      body: JSON.stringify({ product_id: productId, quantity: 1 }),
    });
    window.NM.cart = res.cart;
    syncNavBadges();
    toast(res.message || 'Added to cart!', 'success');
  } catch (err) {
    toast(err.message, 'error');
  } finally {
    if (btn) btn.disabled = false;
  }
}

async function handleWishlistToggle(productId, btn) {
  if (!window.NM.user) {
    toast('Sign in to save items to your wishlist.', 'error');
    setTimeout(() => { window.location.href = `/login.html?next=${encodeURIComponent(window.location.pathname + window.location.search)}`; }, 650);
    return;
  }
  try {
    const res = await api('/api/wishlist/toggle/', {
      method: 'POST',
      body: JSON.stringify({ product_id: productId }),
    });
    if (res.wishlisted) {
      window.NM.wishlistIds.add(productId);
    } else {
      window.NM.wishlistIds.delete(productId);
    }
    if (btn) btn.classList.toggle('active', res.wishlisted);
    syncNavBadges();
    toast(res.message, res.wishlisted ? 'success' : 'info');
  } catch (err) {
    toast(err.message, 'error');
  }
}

function syncNavBadges() {
  const cBadge = document.getElementById('nav-cart-badge');
  if (cBadge) {
    const cnt = window.NM.cart?.item_count || 0;
    cBadge.textContent = cnt;
    cBadge.classList.toggle('empty', cnt === 0);
  }
  const wBadge = document.getElementById('nav-wish-badge');
  if (wBadge) {
    const cnt = window.NM.wishlistIds.size;
    wBadge.textContent = cnt;
    wBadge.classList.toggle('empty', cnt === 0);
  }
}

function renderUserSlot() {
  const slot = document.getElementById('nav-user-slot');
  const adminLi = document.getElementById('admin-nav-li');
  if (!slot) return;
  if (window.NM.user) {
    const name = window.NM.user.first_name || window.NM.user.username;
    slot.innerHTML = `
      <a href="/profile.html" class="user-pill" title="Profile & Addresses">
        <span class="avatar-sm">${esc(name.charAt(0).toUpperCase())}</span>
        <span>${esc(name)}</span>
      </a>
    `;
    if (adminLi) adminLi.classList.toggle('hidden', !window.NM.user.is_admin);
  } else {
    slot.innerHTML = `<a href="/login.html" class="btn btn-outline btn-sm">Sign In</a>`;
    if (adminLi) adminLi.classList.add('hidden');
  }
}

function wireSmartSearch() {
  const input = document.getElementById('smart-search-input');
  const dd = document.getElementById('smart-search-dd');
  if (!input || !dd) return;

  let timer = null;
  async function runQuery(q) {
    try {
      const res = await api(`/api/products/search/?q=${encodeURIComponent(q)}`);
      let histHtml = '';
      try {
        const hist = JSON.parse(localStorage.getItem(SEARCH_HIST_KEY) || '[]');
        if (!q && hist.length) {
          histHtml = `<div class="search-history-row">${hist.map((h) => `<span class="history-chip" onclick="window.location='/products.html?search=${encodeURIComponent(h)}'">${esc(h)}</span>`).join('')}</div>`;
        }
      } catch {}

      let bodyHtml = '';
      if (res.no_results) {
        bodyHtml = `<p style="font-size:0.82rem;color:var(--text-muted);padding:6px 4px;">No exact match for "<strong>${esc(q)}</strong>". Popular picks:</p>` +
          (res.recommendations || []).map((p) => `
            <a href="/product-details.html?slug=${encodeURIComponent(p.slug)}" class="search-dd-item">
              <img src="${esc(mediaUrl(p.image_url))}" alt="${esc(p.name)}">
              <div><h5>${esc(p.name)}</h5><span>${esc(p.brand_name)} · ${money(p.effective_price)}</span></div>
            </a>
          `).join('');
      } else {
        bodyHtml = (res.suggestions || []).map((p) => `
          <a href="/product-details.html?slug=${encodeURIComponent(p.slug)}" class="search-dd-item">
            <img src="${esc(mediaUrl(p.image_url))}" alt="${esc(p.name)}">
            <div><h5>${esc(p.name)}</h5><span>${esc(p.category_name)} · ${money(p.effective_price)}</span></div>
          </a>
        `).join('');
      }
      dd.innerHTML = histHtml + bodyHtml + `<a href="/products.html?search=${encodeURIComponent(q)}" style="display:block;text-align:center;font-size:0.8rem;font-weight:700;color:var(--violet);padding-top:8px;border-top:1px solid var(--border);margin-top:6px;">View all results →</a>`;
      dd.classList.add('open');
    } catch {}
  }

  input.addEventListener('focus', () => runQuery(input.value.trim()));
  input.addEventListener('input', () => {
    clearTimeout(timer);
    timer = setTimeout(() => runQuery(input.value.trim()), 200);
  });
  input.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' && input.value.trim()) {
      pushSearchHistory(input.value.trim());
      window.location.href = `/products.html?search=${encodeURIComponent(input.value.trim())}`;
    }
  });
  document.addEventListener('click', (e) => {
    if (!e.target.closest('#nav-search-box')) dd.classList.remove('open');
  });
}

function wireAssistant() {
  const fab = document.getElementById('assistant-fab');
  const panel = document.getElementById('assistant-panel');
  const close = document.getElementById('assistant-close');
  const body = document.getElementById('assistant-body');
  const form = document.getElementById('assistant-form');
  const input = document.getElementById('assistant-input');
  if (!fab || !panel) return;

  fab.addEventListener('click', () => {
    panel.classList.toggle('open');
    if (panel.classList.contains('open')) input.focus();
  });
  close?.addEventListener('click', () => panel.classList.remove('open'));

  async function askNova(query) {
    if (!query.trim()) return;
    const uMsg = document.createElement('div');
    uMsg.className = 'chat-msg user';
    uMsg.textContent = query;
    body.appendChild(uMsg);
    body.scrollTop = body.scrollHeight;

    const loader = document.createElement('div');
    loader.className = 'chat-msg bot';
    loader.textContent = 'Thinking…';
    body.appendChild(loader);
    body.scrollTop = body.scrollHeight;

    try {
      const res = await api('/api/assistant/', { method: 'POST', body: JSON.stringify({ query }) });
      const formatted = esc(res.reply).replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>').replace(/\*(.*?)\*/g, '<em>$1</em>');
      let prodsHtml = '';
      if (res.products && res.products.length) {
        prodsHtml = res.products.map((p) => `
          <a href="/product-details.html?slug=${encodeURIComponent(p.slug)}" class="chat-product-mini">
            <img src="${esc(mediaUrl(p.image_url))}" alt="${esc(p.name)}">
            <div>
              <strong style="display:block;font-size:0.8rem;line-height:1.2;">${esc(p.name)}</strong>
              <span style="font-size:0.76rem;color:var(--violet);font-weight:700;">${money(p.effective_price)}</span>
            </div>
          </a>
        `).join('');
      }
      let linksHtml = '';
      if (res.links && res.links.length) {
        linksHtml = `<div style="display:flex;flex-wrap:wrap;gap:6px;margin-top:8px;">` +
          res.links.map((l) => `<a href="${esc(l.url)}" class="quick-chip">${esc(l.label)} →</a>`).join('') +
          `</div>`;
      }
      loader.innerHTML = formatted + prodsHtml + linksHtml;
    } catch (err) {
      loader.textContent = 'Sorry, I could not reach the assistant right now.';
    }
    body.scrollTop = body.scrollHeight;
  }

  form?.addEventListener('submit', (e) => {
    e.preventDefault();
    const q = input.value;
    input.value = '';
    askNova(q);
  });
  document.querySelectorAll('.quick-chip[data-q]').forEach((chip) => {
    chip.addEventListener('click', () => askNova(chip.dataset.q));
  });
}

function initIcons() {
  if (window.lucide && typeof window.lucide.createIcons === 'function') {
    window.lucide.createIcons();
  }
}

function initNovaShell(activePage = '') {
  const h = document.getElementById('header-mount');
  if (h) h.innerHTML = getNavbarHtml(activePage);
  const f = document.getElementById('footer-mount');
  if (f) f.innerHTML = getFooterHtml();

  initIcons();
  // Rewrite any static /media/... images when running frontend on a separate port
  if (API_BASE) {
    document.querySelectorAll('img[src^="/media/"]').forEach((img) => {
      img.src = mediaUrl(img.getAttribute('src'));
    });
  }
  wireSmartSearch();
  wireAssistant();
  renderCompareBar();

  document.getElementById('mobile-nav-btn')?.addEventListener('click', () => {
    document.getElementById('nav-links')?.classList.toggle('open');
  });
  window.addEventListener('scroll', () => {
    document.getElementById('nm-navbar')?.classList.toggle('scrolled', window.scrollY > 10);
  }, { passive: true });

  window.NM.ready = (async () => {
    try {
      const me = await api('/api/auth/me/');
      window.NM.user = me.user || null;
    } catch { window.NM.user = null; }
    renderUserSlot();

    if (window.NM.user) {
      try { window.NM.cart = await api('/api/cart/'); } catch {}
      try {
        const wl = await api('/api/wishlist/');
        window.NM.wishlistIds = new Set((wl.items || []).map((i) => i.product.id));
      } catch {}
    } else {
      window.NM.cart = { items: [], item_count: 0, total_amount: '0.00' };
      window.NM.wishlistIds = new Set();
    }
    syncNavBadges();
    initIcons();
  })();
  return window.NM.ready;
}
