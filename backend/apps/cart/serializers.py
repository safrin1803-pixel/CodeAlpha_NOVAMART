from decimal import Decimal
from django.conf import settings
from rest_framework import serializers
from apps.products.serializers import ProductListSerializer
from .models import Cart, CartItem, Coupon, WishlistItem


class CouponSerializer(serializers.ModelSerializer):
    class Meta:
        model = Coupon
        fields = [
            'id', 'code', 'description', 'discount_type', 'discount_value',
            'min_purchase', 'max_discount', 'usage_limit', 'used_count',
            'valid_from', 'valid_until', 'is_active',
        ]


def build_cart_payload(cart: Cart):
    items = list(cart.items.select_related('product', 'product__category', 'product__brand'))
    serialized = []
    subtotal = Decimal('0.00')
    item_count = 0

    for item in items:
        line_total = item.line_total
        subtotal += line_total
        item_count += item.quantity
        serialized.append({
            'id': item.id,
            'product_id': item.product.id,
            'slug': item.product.slug,
            'name': item.product.name,
            'brand_name': item.product.brand.name,
            'category_name': item.product.category.name,
            'image_url': item.product.image_display_url,
            'unit_price': str(item.product.effective_price),
            'original_price': str(item.product.price),
            'discount_percent': item.product.discount_percent,
            'variant': item.variant,
            'stock': item.product.stock,
            'quantity': item.quantity,
            'line_total': str(line_total),
        })

    discount_amount = Decimal('0.00')
    coupon_data = None
    if cart.coupon:
        valid, _msg = cart.coupon.validate_for_subtotal(subtotal)
        if valid:
            discount_amount = cart.coupon.calculate_discount(subtotal)
            coupon_data = {
                'code': cart.coupon.code,
                'description': cart.coupon.description,
                'discount_type': cart.coupon.discount_type,
                'discount_value': str(cart.coupon.discount_value),
            }
        else:
            cart.coupon = None
            cart.save(update_fields=['coupon'])

    threshold = Decimal(str(settings.FREE_SHIPPING_THRESHOLD))
    base_delivery = Decimal(str(settings.STANDARD_DELIVERY_CHARGE))
    delivery_charge = Decimal('0.00') if (subtotal == 0 or subtotal >= threshold) else base_delivery
    total_amount = max(Decimal('0.00'), subtotal - discount_amount + delivery_charge)

    return {
        'id': cart.id,
        'items': serialized,
        'item_count': item_count,
        'subtotal': str(subtotal),
        'discount_amount': str(discount_amount),
        'delivery_charge': str(delivery_charge),
        'free_shipping_threshold': str(threshold),
        'total_amount': str(total_amount),
        'coupon': coupon_data,
    }


class WishlistItemSerializer(serializers.ModelSerializer):
    product = ProductListSerializer(read_only=True)

    class Meta:
        model = WishlistItem
        fields = ['id', 'product', 'added_at']
