import mimetypes
from pathlib import Path
from django.conf import settings
from django.contrib import admin
from django.http import FileResponse, Http404
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.accounts import views as acc_views
from apps.products import views as prod_views
from apps.cart import views as cart_views
from apps.orders import views as order_views
from apps.reviews import views as rev_views
from apps.recommendations import views as rec_views
from apps.analytics import views as ana_views

router = DefaultRouter()
router.register(r'addresses', acc_views.AddressViewSet, basename='address')
router.register(r'admin/products', prod_views.AdminProductViewSet, basename='admin-product')
router.register(r'admin/categories', prod_views.AdminCategoryViewSet, basename='admin-category')
router.register(r'admin/brands', prod_views.AdminBrandViewSet, basename='admin-brand')
router.register(r'admin/coupons', cart_views.AdminCouponViewSet, basename='admin-coupon')


def serve_frontend_file(request, filename='index.html'):
    frontend_root = Path(settings.FRONTEND_DIR).resolve()
    target = (frontend_root / filename).resolve()
    if not str(target).startswith(str(frontend_root)) or not target.is_file():
        raise Http404('Page not found')
    ctype, _ = mimetypes.guess_type(str(target))
    return FileResponse(open(target, 'rb'), content_type=ctype or 'application/octet-stream')


def serve_media_file(request, subpath):
    media_root = Path(settings.MEDIA_ROOT).resolve()
    target = (media_root / subpath).resolve()
    if not str(target).startswith(str(media_root)) or not target.is_file():
        raise Http404('Media not found')
    ctype, _ = mimetypes.guess_type(str(target))
    return FileResponse(open(target, 'rb'), content_type=ctype or 'application/octet-stream')


urlpatterns = [
    path('django-admin/', admin.site.urls),

    # Accounts & Auth
    path('api/auth/csrf/', acc_views.csrf_view),
    path('api/auth/me/', acc_views.me_view),
    path('api/auth/register/', acc_views.register_view),
    path('api/auth/login/', acc_views.login_view),
    path('api/auth/logout/', acc_views.logout_view),
    path('api/auth/profile/', acc_views.update_profile_view),
    path('api/auth/forgot-password/', acc_views.forgot_password_request_view),
    path('api/auth/reset-password/', acc_views.reset_password_confirm_view),
    path('api/notifications/', acc_views.notifications_view),
    path('api/notifications/read/', acc_views.mark_notifications_read_view),
    path('api/newsletter/', acc_views.newsletter_subscribe_view),
    path('api/admin/customers/', acc_views.admin_customers_view),
    path('api/admin/customers/<int:user_id>/toggle/', acc_views.admin_toggle_customer_view),

    # Products & Smart Search & Comparison
    path('api/categories/', prod_views.category_list_view),
    path('api/brands/', prod_views.brand_list_view),
    path('api/products/', prod_views.product_list_view),
    path('api/products/search/', prod_views.smart_search_view),
    path('api/products/compare/', prod_views.compare_products_view),
    path('api/products/<str:identifier>/', prod_views.product_detail_view),
    path('api/admin/low-stock/', prod_views.admin_low_stock_view),

    # Cart, Coupons & Wishlist
    path('api/cart/', cart_views.cart_detail_view),
    path('api/cart/items/', cart_views.cart_add_item_view),
    path('api/cart/items/<int:item_id>/', cart_views.cart_update_item_view),
    path('api/cart/items/<int:item_id>/remove/', cart_views.cart_remove_item_view),
    path('api/cart/coupon/', cart_views.apply_coupon_view),
    path('api/coupons/active/', cart_views.active_coupons_view),
    path('api/wishlist/', cart_views.wishlist_detail_view),
    path('api/wishlist/toggle/', cart_views.wishlist_toggle_view),
    path('api/wishlist/<int:product_id>/remove/', cart_views.wishlist_remove_view),
    path('api/wishlist/<int:product_id>/move-to-cart/', cart_views.wishlist_move_to_cart_view),

    # Orders & Admin Order Mgmt
    path('api/orders/', order_views.my_orders_view),
    path('api/orders/create/', order_views.create_order_view),
    path('api/orders/<str:order_number>/', order_views.order_detail_view),
    path('api/orders/<str:order_number>/cancel/', order_views.request_cancel_order_view),
    path('api/orders/<str:order_number>/return/', order_views.request_return_order_view),
    path('api/admin/orders/', order_views.admin_orders_list_view),
    path('api/admin/orders/<str:order_number>/status/', order_views.admin_update_order_status_view),

    # Reviews
    path('api/reviews/<int:product_id>/', rev_views.product_reviews_view),
    path('api/reviews/<int:product_id>/create/', rev_views.create_review_view),

    # Recommendations & AI Shopping Assistant
    path('api/recommendations/', rec_views.recommendations_view),
    path('api/assistant/', rec_views.ai_assistant_view),

    # Admin Analytics
    path('api/admin/analytics/', ana_views.admin_analytics_overview_view),

    # DRF Router
    path('api/', include(router.urls)),

    # Media
    path('media/<path:subpath>', serve_media_file),

    # Frontend Pages (HTML/CSS/JS served cleanly from separate frontend/ folder)
    path('', serve_frontend_file, {'filename': 'index.html'}),
    path('css/<path:subpath>', lambda req, subpath: serve_frontend_file(req, f'css/{subpath}')),
    path('js/<path:subpath>', lambda req, subpath: serve_frontend_file(req, f'js/{subpath}')),
    path('assets/<path:subpath>', lambda req, subpath: serve_frontend_file(req, f'assets/{subpath}')),
    path('<str:filename>', serve_frontend_file),
]
