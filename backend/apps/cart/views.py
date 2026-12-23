from rest_framework import permissions, status, viewsets
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from apps.products.models import Product
from .models import Cart, CartItem, Coupon, Wishlist, WishlistItem
from .serializers import CouponSerializer, WishlistItemSerializer, build_cart_payload


def get_or_create_cart(request):
    if request.user.is_authenticated:
        cart, _ = Cart.objects.get_or_create(user=request.user)
        return cart
    if not request.session.session_key:
        request.session.create()
    cart, _ = Cart.objects.get_or_create(session_key=request.session.session_key, user=None)
    return cart


@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def cart_detail_view(request):
    if not request.user.is_authenticated:
        return Response({
            'items': [],
            'item_count': 0,
            'subtotal': '0.00',
            'discount_amount': '0.00',
            'delivery_charge': '0.00',
            'free_shipping_threshold': '2999.00',
            'total_amount': '0.00',
            'coupon': None,
            'auth_required': True,
        })
    cart = get_or_create_cart(request)
    return Response(build_cart_payload(cart))


@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def cart_add_item_view(request):
    if not request.user.is_authenticated:
        return Response(
            {'error': 'Please sign in to add items to your cart.'},
            status=status.HTTP_401_UNAUTHORIZED
        )
    product_id = request.data.get('product_id')
    try:
        quantity = int(request.data.get('quantity', 1))
    except (TypeError, ValueError):
        return Response({'error': 'Invalid quantity.'}, status=status.HTTP_400_BAD_REQUEST)
    if quantity < 1 or quantity > 50:
        return Response({'error': 'Quantity must be between 1 and 50.'}, status=status.HTTP_400_BAD_REQUEST)

    product = Product.objects.filter(pk=product_id, is_active=True).first()
    if not product:
        return Response({'error': 'Product not found.'}, status=status.HTTP_404_NOT_FOUND)
    if product.stock <= 0:
        return Response({'error': f'{product.name} is currently out of stock.'}, status=status.HTTP_400_BAD_REQUEST)

    variant = str(request.data.get('variant', '')).strip()
    if not variant:
        first_v = product.variants[0] if product.variants else None
        variant = first_v.get('name', 'Standard') if isinstance(first_v, dict) else (first_v or 'Standard')

    cart = get_or_create_cart(request)
    existing = CartItem.objects.filter(cart=cart, product=product, variant=variant).first()
    if not existing:
        if quantity > product.stock:
            return Response(
                {'error': f'Only {product.stock} unit(s) available in stock for {product.name}.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        CartItem.objects.create(cart=cart, product=product, variant=variant, quantity=quantity)
    else:
        new_qty = existing.quantity + quantity
        if new_qty > product.stock:
            return Response(
                {'error': f'Only {product.stock} unit(s) available in stock for {product.name}.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        existing.quantity = new_qty
        existing.save()

    return Response({
        'message': f'{product.name} added to your cart.',
        'cart': build_cart_payload(cart),
    }, status=status.HTTP_201_CREATED)


@api_view(['PATCH'])
@permission_classes([permissions.AllowAny])
def cart_update_item_view(request, item_id):
    if not request.user.is_authenticated:
        return Response({'error': 'Please sign in to update your cart.'}, status=status.HTTP_401_UNAUTHORIZED)
    cart = get_or_create_cart(request)
    item = CartItem.objects.filter(pk=item_id, cart=cart).select_related('product').first()
    if not item:
        return Response({'error': 'Cart item not found.'}, status=status.HTTP_404_NOT_FOUND)

    try:
        quantity = int(request.data.get('quantity', 1))
    except (TypeError, ValueError):
        return Response({'error': 'Invalid quantity.'}, status=status.HTTP_400_BAD_REQUEST)

    if quantity <= 0:
        item.delete()
        return Response({'message': 'Item removed from cart.', 'cart': build_cart_payload(cart)})

    if quantity > item.product.stock:
        return Response(
            {'error': f'Only {item.product.stock} unit(s) available in stock.'},
            status=status.HTTP_400_BAD_REQUEST
        )
    item.quantity = quantity
    item.save()
    return Response({'cart': build_cart_payload(cart)})


@api_view(['DELETE'])
@permission_classes([permissions.AllowAny])
def cart_remove_item_view(request, item_id):
    if not request.user.is_authenticated:
        return Response({'error': 'Please sign in to manage your cart.'}, status=status.HTTP_401_UNAUTHORIZED)
    cart = get_or_create_cart(request)
    CartItem.objects.filter(pk=item_id, cart=cart).delete()
    return Response({'message': 'Item removed from cart.', 'cart': build_cart_payload(cart)})


@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def apply_coupon_view(request):
    if not request.user.is_authenticated:
        return Response({'error': 'Please sign in to apply a coupon code.'}, status=status.HTTP_401_UNAUTHORIZED)
    code = str(request.data.get('code', '')).strip().upper()
    cart = get_or_create_cart(request)
    if not code:
        cart.coupon = None
        cart.save(update_fields=['coupon'])
        return Response({'message': 'Coupon removed.', 'cart': build_cart_payload(cart)})

    coupon = Coupon.objects.filter(code__iexact=code).first()
    if not coupon:
        return Response({'error': f'Coupon "{code}" not found. Try NOVA10 or SAVE500.'}, status=status.HTTP_404_NOT_FOUND)

    payload = build_cart_payload(cart)
    from decimal import Decimal
    subtotal = Decimal(payload['subtotal'])
    valid, reason = coupon.validate_for_subtotal(subtotal)
    if not valid:
        return Response({'error': reason}, status=status.HTTP_400_BAD_REQUEST)

    cart.coupon = coupon
    cart.save(update_fields=['coupon'])
    return Response({
        'message': f'Coupon {coupon.code} applied successfully!',
        'cart': build_cart_payload(cart),
    })


@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def active_coupons_view(request):
    from django.utils import timezone
    now = timezone.now()
    coupons = Coupon.objects.filter(is_active=True, valid_from__lte=now, valid_until__gte=now)
    return Response({'coupons': CouponSerializer(coupons, many=True).data})


# Wishlist APIs (authenticated)
@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def wishlist_detail_view(request):
    wishlist, _ = Wishlist.objects.get_or_create(user=request.user)
    items = wishlist.items.select_related('product', 'product__category', 'product__brand')
    return Response({'items': WishlistItemSerializer(items, many=True).data})


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def wishlist_toggle_view(request):
    product_id = request.data.get('product_id')
    product = Product.objects.filter(pk=product_id, is_active=True).first()
    if not product:
        return Response({'error': 'Product not found.'}, status=status.HTTP_404_NOT_FOUND)
    wishlist, _ = Wishlist.objects.get_or_create(user=request.user)
    existing = WishlistItem.objects.filter(wishlist=wishlist, product=product).first()
    if existing:
        existing.delete()
        return Response({'wishlisted': False, 'message': f'Removed {product.name} from wishlist.'})
    WishlistItem.objects.create(wishlist=wishlist, product=product)
    return Response({'wishlisted': True, 'message': f'Saved {product.name} to wishlist.'}, status=status.HTTP_201_CREATED)


@api_view(['DELETE'])
@permission_classes([permissions.IsAuthenticated])
def wishlist_remove_view(request, product_id):
    wishlist, _ = Wishlist.objects.get_or_create(user=request.user)
    WishlistItem.objects.filter(wishlist=wishlist, product_id=product_id).delete()
    return Response({'message': 'Removed from wishlist.'})


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def wishlist_move_to_cart_view(request, product_id):
    wishlist, _ = Wishlist.objects.get_or_create(user=request.user)
    product = Product.objects.filter(pk=product_id, is_active=True).first()
    if not product:
        return Response({'error': 'Product not found.'}, status=status.HTTP_404_NOT_FOUND)
    if product.stock <= 0:
        return Response({'error': f'{product.name} is currently out of stock.'}, status=status.HTTP_400_BAD_REQUEST)
    cart = get_or_create_cart(request)
    first_v = product.variants[0] if product.variants else None
    variant = first_v.get('name', 'Standard') if isinstance(first_v, dict) else (first_v or 'Standard')
    ci, created = CartItem.objects.get_or_create(cart=cart, product=product, variant=variant, defaults={'quantity': 1})
    if not created and ci.quantity < product.stock:
        ci.quantity += 1
        ci.save()
    WishlistItem.objects.filter(wishlist=wishlist, product=product).delete()
    return Response({'message': f'Moved {product.name} to cart.', 'cart': build_cart_payload(cart)})


class AdminCouponViewSet(viewsets.ModelViewSet):
    queryset = Coupon.objects.all().order_by('-created_at')
    serializer_class = CouponSerializer
    permission_classes = [permissions.IsAdminUser]
    pagination_class = None
