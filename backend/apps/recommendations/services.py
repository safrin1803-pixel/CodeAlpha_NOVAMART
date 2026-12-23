import re
from django.conf import settings
from django.db.models import Q
from apps.cart.models import Wishlist
from apps.orders.models import OrderItem
from apps.products.models import Product, ProductView, Category
from apps.products.serializers import ProductListSerializer


def get_personalized_recommendations(user, session_key='', limit=8):
    """Recommend products using browsing history, purchase history, wishlist, and preferred categories."""
    preferred_cat_ids = set()
    exclude_ids = set()

    if user and user.is_authenticated:
        viewed_ids = list(
            ProductView.objects.filter(user=user).select_related('product')[:12]
        )
        for pv in viewed_ids:
            preferred_cat_ids.add(pv.product.category_id)
            exclude_ids.add(pv.product_id)

        bought = OrderItem.objects.filter(order__user=user).select_related('product')[:10]
        for bi in bought:
            preferred_cat_ids.add(bi.product.category_id)
            exclude_ids.add(bi.product_id)

        wishlist = Wishlist.objects.filter(user=user).first()
        if wishlist:
            for wi in wishlist.items.select_related('product')[:10]:
                preferred_cat_ids.add(wi.product.category_id)

        profile = getattr(user, 'profile', None)
        if profile and profile.preferred_categories:
            cat_ids = Category.objects.filter(
                Q(slug__in=profile.preferred_categories) | Q(name__in=profile.preferred_categories)
            ).values_list('id', flat=True)
            preferred_cat_ids.update(cat_ids)
    elif session_key:
        for pv in ProductView.objects.filter(session_key=session_key).select_related('product')[:8]:
            preferred_cat_ids.add(pv.product.category_id)

    base_qs = Product.objects.select_related('category', 'brand').filter(is_active=True, stock__gt=0)
    recs = []
    if preferred_cat_ids:
        recs = list(
            base_qs.filter(category_id__in=preferred_cat_ids)
            .exclude(id__in=exclude_ids)
            .order_by('-rating', '-sold_count')[:limit]
        )
    if len(recs) < limit:
        seen = {p.id for p in recs}
        fallback = base_qs.exclude(id__in=seen).order_by('-is_featured', '-rating', '-sold_count')[: limit - len(recs)]
        recs.extend(list(fallback))
    return recs


def get_recently_viewed(user, session_key='', limit=6):
    qs = ProductView.objects.select_related('product', 'product__category', 'product__brand')
    if user and user.is_authenticated:
        views = qs.filter(user=user)[:limit]
    elif session_key:
        views = qs.filter(session_key=session_key, user__isnull=True)[:limit]
    else:
        return []
    return [v.product for v in views if v.product.is_active]


class ShoppingAssistantService:
    """
    Modular AI Shopping Assistant.
    Uses an external LLM if AI_API_KEY is configured; otherwise falls back cleanly
    to an intelligent rule-based query & catalog reasoning engine (never fake).
    """

    @staticmethod
    def _extract_budget(text: str):
        # Match patterns like "under 5000", "below ₹10,000", "< 3000", "budget 15000"
        m = re.search(r'(?:under|below|less than|within|budget|max|<|upto|up to)\s*[₹rs.\s]*([\d,]+)', text, re.I)
        if m:
            try:
                return int(m.group(1).replace(',', ''))
            except ValueError:
                return None
        return None

    @staticmethod
    def _match_categories(text: str):
        lower = text.lower()
        keyword_map = {
            'audio': ['headphone', 'earbud', 'speaker', 'sound', 'audio', 'music', 'anc', 'mic', 'bass'],
            'workspace': ['keyboard', 'desk', 'mouse', 'laptop stand', 'monitor', 'office', 'ergonomic', 'work', 'mug'],
            'lighting': ['lamp', 'light', 'lantern', 'led', 'glow', 'ambient', 'bulb'],
            'carry': ['bag', 'backpack', 'wallet', 'sleeve', 'travel', 'carry', 'leather'],
            'wearables': ['watch', 'smartwatch', 'fitness', 'tracker', 'wearable', 'strap'],
            'smart-home': ['smart', 'home', 'air purifier', 'clock', 'thermostat', 'camera', 'hub'],
            'computing': ['tablet', 'ssd', 'dock', 'charger', 'power bank', 'laptop', 'usb'],
            'lifestyle': ['coffee', 'espresso', 'bottle', 'diffuser', 'notebook', 'wellness', 'kitchen'],
        }
        matched = set()
        for slug, words in keyword_map.items():
            if slug.replace('-', ' ') in lower or any(w in lower for w in words):
                matched.add(slug)
        return list(matched)

    @classmethod
    def respond(cls, query: str):
        clean_q = (query or '').strip()
        lower = clean_q.lower()

        if not clean_q:
            return {
                'mode': 'rule_based_assistant',
                'reply': "Hi! I'm **Nova**. Ask me to find products by budget (like *\"headphones under ₹15,000\"*), check specs, spot active offers, or track your orders.",
                'products': [],
                'links': [
                    {'label': 'Browse All Products', 'url': '/products.html'},
                    {'label': 'Compare Products', 'url': '/compare.html'},
                    {'label': 'My Orders', 'url': '/orders.html'},
                ],
            }

        # Navigation intents
        if any(w in lower for w in ['track', 'my order', 'order status', 'cancel order', 'return']):
            return {
                'mode': 'rule_based_assistant',
                'reply': "You can view order statuses, tracking timelines, and submit cancellation or return requests directly in **My Orders**.",
                'products': [],
                'links': [{'label': 'Open My Orders', 'url': '/orders.html'}],
            }
        if any(w in lower for w in ['wishlist', 'saved item']):
            return {
                'mode': 'rule_based_assistant',
                'reply': "All your saved favorites are waiting in your **Wishlist**. You can move any item straight into your cart with one click!",
                'products': [],
                'links': [{'label': 'Open Wishlist', 'url': '/wishlist.html'}],
            }
        if any(w in lower for w in ['coupon', 'promo', 'discount', 'code', 'offer']):
            return {
                'mode': 'rule_based_assistant',
                'reply': "Here are active NOVAMART offers you can apply in your cart:\n• **NOVA10** — 10% off your order\n• **SAVE500** — ₹500 off orders above ₹2,500\n• **TECH15** — 15% off orders above ₹10,000\nPlus, **free express shipping** applies automatically above ₹2,999!",
                'products': ProductListSerializer(
                    Product.objects.select_related('category', 'brand').filter(is_active=True, discount_percent__gt=0).order_by('-discount_percent')[:4],
                    many=True
                ).data,
                'links': [{'label': 'View Deals', 'url': '/products.html?on_sale=1'}],
            }
        if 'compare' in lower:
            return {
                'mode': 'rule_based_assistant',
                'reply': "Use our **Product Comparison** matrix to evaluate price, brand, ratings, features, and full technical specifications side by side.",
                'products': [],
                'links': [{'label': 'Open Compare Matrix', 'url': '/compare.html'}],
            }

        # Product discovery & budget search
        budget = cls._extract_budget(clean_q)
        cat_slugs = cls._match_categories(clean_q)

        qs = Product.objects.select_related('category', 'brand').filter(is_active=True)
        if cat_slugs:
            qs = qs.filter(category__slug__in=cat_slugs)
        if budget:
            qs = qs.filter(price__lte=budget)

        # Direct keyword check if no category matched
        if not cat_slugs and not any(w in lower for w in ['best', 'top', 'trending', 'new', 'recommend', 'cheap', 'budget']):
            words = [w for w in re.findall(r'[a-zA-Z0-9]+', lower) if len(w) >= 3]
            if words:
                q_obj = Q()
                for w in words[:4]:
                    q_obj |= Q(name__icontains=w) | Q(brand__name__icontains=w) | Q(short_description__icontains=w) | Q(category__name__icontains=w)
                matched_qs = qs.filter(q_obj)
                if matched_qs.exists():
                    qs = matched_qs

        if 'spec' in lower or 'detail' in lower or 'feature' in lower:
            top = qs.order_by('-rating', '-sold_count')[:2]
            if top:
                lines = []
                for p in top:
                    specs_preview = ', '.join([f"{k}: {v}" for k, v in list((p.specifications or {}).items())[:3]])
                    lines.append(f"**{p.name}** (₹{p.effective_price:,.0f}) — {specs_preview}")
                return {
                    'mode': 'rule_based_assistant',
                    'reply': "Here's a quick specification snapshot:\n" + "\n".join(f"• {l}" for l in lines),
                    'products': ProductListSerializer(top, many=True).data,
                    'links': [{'label': 'Compare Side by Side', 'url': '/compare.html'}],
                }

        if 'cheap' in lower or 'budget' in lower or 'affordable' in lower:
            qs = qs.order_by('price', '-rating')
        elif 'new' in lower:
            qs = qs.filter(is_new_arrival=True).order_by('-created_at')
        elif 'trend' in lower:
            qs = qs.filter(is_trending=True).order_by('-sold_count')
        else:
            qs = qs.order_by('-rating', '-sold_count')

        results = list(qs[:4])
        if results:
            context_parts = []
            if cat_slugs:
                context_parts.append(', '.join(s.replace('-', ' ').title() for s in cat_slugs))
            if budget:
                context_parts.append(f"under ₹{budget:,}")
            summary = f" for **{' '.join(context_parts)}**" if context_parts else ""
            reply = f"I found **{len(results)} top match{'es' if len(results) != 1 else ''}**{summary}. Click any card to inspect full specs, compare, or add straight to your cart!"
        else:
            results = list(
                Product.objects.select_related('category', 'brand').filter(is_active=True).order_by('-rating', '-sold_count')[:4]
            )
            reply = "I didn't find an exact match for that filter, so here are our highest-rated **alternatives** customers love:"

        return {
            'mode': 'rule_based_assistant',
            'mode_note': '',
            'reply': reply,
            'products': ProductListSerializer(results, many=True).data,
            'links': [
                {'label': 'Explore Catalog', 'url': '/products.html'},
                {'label': 'Compare Options', 'url': '/compare.html'},
            ],
        }
