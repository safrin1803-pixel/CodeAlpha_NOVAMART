# NOVAMART — E-Commerce Web Application

A full-stack e-commerce platform built with **HTML5, CSS3, Vanilla JavaScript (ES6+), Chart.js, Lucide Icons** on the frontend and **Python, Django, Django REST Framework, PostgreSQL (with SQLite fallback)** on the backend.

## Features

### Customer Storefront
- **Home (`index.html`):** Editorial hero banner, 8 featured categories, trending products, best sellers, new arrivals, seasonal offers, personalized recommendations (*Picked for You*), and newsletter signup.
- **Shop Collection (`products.html`):** Dynamic filtering by search keyword, category, brand, price range, minimum rating, in-stock and on-sale toggles, sorting, and pagination.
- **Product Details (`product-details.html`):** Gallery, SKU, live stock status, variant selector, quantity stepper, wishlist toggle, product comparison, specifications table, and **verified-purchase reviews**.
- **Authentication (`login.html`, `register.html`, `profile.html`):** Secure registration/login/logout, CSRF protection, password reset workflow, profile editing, address book CRUD, notifications center, and recently viewed items.
- **Shopping Cart & Checkout (`cart.html`, `checkout.html`):** Sign-in required to add/update/manage cart items, promo code engine (`NOVA10`, `SAVE500`, `TECH15`), delivery address selection, **Cash on Delivery** and clearly labelled **Sandbox Test Online Payment / UPI** (no real charges), transactional order placement preventing overselling (`select_for_update`), and order confirmation.
- **Orders (`orders.html`), Wishlist (`wishlist.html`), & Comparison (`compare.html`):** Tracking timeline, order cancellation (auto-restoring stock), return requests, saved favorites, and side-by-side spec comparison (up to 4 products).
- **Shopping Concierge:** Floating help widget for budget product discovery, active promo lookup, specification snapshots, and order navigation (supports optional `AI_API_KEY` env config with a working built-in rule-based engine).

### Administrator Dashboard (`admin-dashboard.html`)
- Strictly role-protected (`IsAdminUser`; customers receive `403 Forbidden`).
- **Analytics:** Live KPI cards + Chart.js Revenue Trend, Order Status Breakdown, and Category Revenue charts.
- **Management:** Full product CRUD (with image upload & `ProtectedError` delete guard), categories, brands, coupons, order status updates, customer enable/disable, and low-stock alerts with quick restock.

## Test Accounts

| Role | Email | Password |
|---|---|---|
| **Admin** | `admin@novamart.store` | `NovaAdmin123` |
| **Customer** | `customer@novamart.store` | `NovaCustomer123` |

## Active Promo Codes
- **`NOVA10`** — 10% off your order
- **`SAVE500`** — Flat ₹500 off orders above ₹2,500
- **`TECH15`** — 15% off orders above ₹10,000

## Setup Instructions

```bash
pip install -r requirements.txt
cp .env.example .env   # Optional; defaults to SQLite fallback
python backend/manage.py migrate
python backend/seed_data.py
```

### Option 1 — Run Unified (Single Terminal)
```bash
python backend/manage.py runserver 127.0.0.1:8080
```
- Storefront: **http://127.0.0.1:8080/**
- Admin Dashboard: **http://127.0.0.1:8080/admin-dashboard.html**
- Django Admin (DB Viewer): **http://127.0.0.1:8080/django-admin/**

### Option 2 — Run Frontend & Backend Separately (Two Terminals)
**Terminal 1 (Backend API):**
```bash
python backend/manage.py runserver 127.0.0.1:8080
```
**Terminal 2 (Frontend Static Server):**
```bash
python -m http.server 5500 --bind 127.0.0.1 --directory frontend
```
- Frontend: **http://127.0.0.1:5500/index.html** (CORS, rotated CSRF tokens, and `/media/` URLs auto-configure to `http://127.0.0.1:8080`).

> Always use `127.0.0.1` on both URLs (or `localhost` on both) so session cookies stay consistent.

### Switching to PostgreSQL
Update `.env` and re-run `migrate` + `seed_data.py`:
```env
DB_ENGINE=postgresql
DB_NAME=novamart
DB_USER=postgres
DB_PASSWORD=your_password
DB_HOST=127.0.0.1
DB_PORT=5432
```

## Project Structure
```text
NOVAMART/
├── backend/
│   ├── manage.py
│   ├── seed_data.py
│   ├── config/          # settings.py, urls.py, wsgi.py
│   ├── apps/
│   │   ├── accounts/    # Auth, Profile, Addresses, Notifications, Reset Token, Admin Customers
│   │   ├── products/    # Categories, Brands, Products, Gallery, Views, Search, Compare, Admin CRUD
│   │   ├── cart/        # Auth-required Cart, Wishlist, Coupons
│   │   ├── orders/      # Orders, Transactional Checkout, Cancel/Return, Admin Orders
│   │   ├── payments/    # Payment records (COD & Sandbox test authorizations)
│   │   ├── reviews/     # Verified-purchase Reviews & Rating aggregation
│   │   ├── recommendations/ # Personalized picks & Shopping Concierge
│   │   └── analytics/   # Admin KPIs & Chart.js datasets
│   └── media/products/  # 34 local product & hero images
├── frontend/            # 12 HTML5/CSS3/Vanilla JS pages
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```
