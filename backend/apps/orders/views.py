import uuid
from decimal import Decimal
from django.conf import settings
from django.db import transaction
from django.utils import timezone
from rest_framework import permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from apps.accounts.models import Address, Notification
from apps.cart.models import Cart
from apps.cart.serializers import build_cart_payload
from apps.payments.models import Payment
from apps.products.models import Product
from .models import Order, OrderItem
from .serializers import OrderSerializer


def _generate_order_number():
    year = timezone.now().year
    rand = uuid.uuid4().hex[:6].upper()
    return f"NM-{year}-{rand}"


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def create_order_view(request):
    cart = Cart.objects.filter(user=request.user).first()
    if not cart or not cart.items.exists():
        return Response({'error': 'Your shopping cart is empty.'}, status=status.HTTP_400_BAD_REQUEST)

    payment_method = str(request.data.get('payment_method', 'cod')).strip()
    if payment_method not in ('cod', 'sandbox_card', 'sandbox_upi'):
        return Response({'error': 'Invalid payment method.'}, status=status.HTTP_400_BAD_REQUEST)

    address_id = request.data.get('address_id')
    if address_id:
        addr = Address.objects.filter(pk=address_id, user=request.user).first()
        if not addr:
            return Response({'error': 'Selected delivery address not found.'}, status=status.HTTP_404_NOT_FOUND)
        shipping_name = addr.full_name
        shipping_phone = addr.phone
        shipping_street = f"{addr.street_address}{(', ' + addr.apartment) if addr.apartment else ''}"
        shipping_city = addr.city
        shipping_state = addr.state
        shipping_postal_code = addr.postal_code
        shipping_country = addr.country
    else:
        shipping_name = str(request.data.get('shipping_name', '')).strip()
        shipping_phone = str(request.data.get('shipping_phone', '')).strip()
        shipping_street = str(request.data.get('shipping_street', '')).strip()
        shipping_city = str(request.data.get('shipping_city', '')).strip()
        shipping_state = str(request.data.get('shipping_state', '')).strip()
        shipping_postal_code = str(request.data.get('shipping_postal_code', '')).strip()
        shipping_country = str(request.data.get('shipping_country', 'India')).strip() or 'India'

        if not all([shipping_name, shipping_phone, shipping_street, shipping_city, shipping_state, shipping_postal_code]):
            return Response({'error': 'Please complete all required delivery address fields.'}, status=status.HTTP_400_BAD_REQUEST)

    customer_note = str(request.data.get('customer_note', '')).strip()[:500]

    # Atomic transaction to prevent overselling & ensure consistent inventory updates
    with transaction.atomic():
        cart_items = list(cart.items.select_related('product'))
        product_ids = [ci.product_id for ci in cart_items]
        locked_products = {
            p.id: p for p in Product.objects.select_for_update().filter(id__in=product_ids)
        }

        subtotal = Decimal('0.00')
        for ci in cart_items:
            prod = locked_products.get(ci.product_id)
            if not prod or not prod.is_active:
                return Response({'error': f'{ci.product.name} is no longer available.'}, status=status.HTTP_400_BAD_REQUEST)
            if prod.stock < ci.quantity:
                return Response(
                    {'error': f'Insufficient stock for {prod.name}. Only {prod.stock} unit(s) remaining.'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            subtotal += (prod.effective_price * ci.quantity).quantize(Decimal('0.01'))

        discount_amount = Decimal('0.00')
        coupon = cart.coupon
        coupon_code = ''
        if coupon:
            valid, msg = coupon.validate_for_subtotal(subtotal)
            if not valid:
                return Response({'error': msg}, status=status.HTTP_400_BAD_REQUEST)
            discount_amount = coupon.calculate_discount(subtotal)
            coupon_code = coupon.code
            coupon.used_count += 1
            coupon.save(update_fields=['used_count'])

        threshold = Decimal(str(settings.FREE_SHIPPING_THRESHOLD))
        delivery_charge = Decimal('0.00') if subtotal >= threshold else Decimal(str(settings.STANDARD_DELIVERY_CHARGE))
        total_amount = max(Decimal('0.00'), subtotal - discount_amount + delivery_charge)

        order = Order.objects.create(
            order_number=_generate_order_number(),
            user=request.user,
            status='confirmed',
            payment_method=payment_method,
            coupon=coupon,
            coupon_code=coupon_code,
            subtotal=subtotal,
            discount_amount=discount_amount,
            delivery_charge=delivery_charge,
            total_amount=total_amount,
            shipping_name=shipping_name,
            shipping_phone=shipping_phone,
            shipping_street=shipping_street,
            shipping_city=shipping_city,
            shipping_state=shipping_state,
            shipping_postal_code=shipping_postal_code,
            shipping_country=shipping_country,
            customer_note=customer_note,
            tracking_number=f"TRK{uuid.uuid4().hex[:8].upper()}",
        )

        for ci in cart_items:
            prod = locked_products[ci.product_id]
            unit_price = prod.effective_price
            OrderItem.objects.create(
                order=order,
                product=prod,
                product_name=prod.name,
                product_sku=prod.sku,
                product_image=prod.image_display_url,
                variant=ci.variant,
                unit_price=unit_price,
                quantity=ci.quantity,
                line_total=(unit_price * ci.quantity).quantize(Decimal('0.01')),
            )
            prod.stock -= ci.quantity
            prod.sold_count += ci.quantity
            prod.save(update_fields=['stock', 'sold_count'])

        # Clearly labelled payment record (sandbox for online test flows, pending for COD)
        is_online = payment_method in ('sandbox_card', 'sandbox_upi')
        Payment.objects.create(
            order=order,
            method=payment_method,
            amount=total_amount,
            status='sandbox_authorized' if is_online else 'pending',
            transaction_ref=f"{'SBX' if is_online else 'COD'}-{uuid.uuid4().hex[:10].upper()}",
            is_sandbox=True if is_online else False,
            metadata={
                'note': (
                    'Sandbox test authorization only — no real payment was charged.'
                    if is_online else 'Cash on Delivery — payable upon delivery.'
                )
            },
        )

        cart.items.all().delete()
        cart.coupon = None
        cart.save(update_fields=['coupon'])

        Notification.objects.create(
            user=request.user,
            title=f'Order {order.order_number} Confirmed',
            message=f'Your order total of ₹{total_amount:,.2f} has been confirmed and is preparing for dispatch.',
            notif_type='order',
            link='/orders.html',
        )

    order_full = Order.objects.prefetch_related('items').select_related('payment', 'user').get(pk=order.pk)
    return Response({
        'message': f'Order {order.order_number} placed successfully!',
        'order': OrderSerializer(order_full).data,
        'cart': build_cart_payload(cart),
    }, status=status.HTTP_201_CREATED)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def my_orders_view(request):
    orders = Order.objects.filter(user=request.user).prefetch_related('items').select_related('payment', 'user')
    return Response({'orders': OrderSerializer(orders, many=True).data})


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def order_detail_view(request, order_number):
    qs = Order.objects.prefetch_related('items').select_related('payment', 'user')
    order = qs.filter(order_number=order_number).first()
    if not order:
        return Response({'error': 'Order not found.'}, status=status.HTTP_404_NOT_FOUND)
    if order.user != request.user and not request.user.is_staff:
        return Response({'error': 'Forbidden.'}, status=status.HTTP_403_FORBIDDEN)
    return Response({'order': OrderSerializer(order).data})


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def request_cancel_order_view(request, order_number):
    reason = str(request.data.get('reason', 'Customer requested cancellation')).strip()[:300]
    with transaction.atomic():
        order = Order.objects.select_for_update().filter(order_number=order_number, user=request.user).first()
        if not order:
            return Response({'error': 'Order not found.'}, status=status.HTTP_404_NOT_FOUND)
        if order.status not in ('pending', 'confirmed', 'processing'):
            return Response(
                {'error': f'Cannot cancel an order in "{order.get_status_display()}" status.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        if order.status in ('pending', 'confirmed'):
            order.status = 'cancelled'
            order.request_reason = reason
            order.save(update_fields=['status', 'request_reason', 'updated_at'])
            for item in order.items.select_related('product'):
                prod = Product.objects.select_for_update().get(pk=item.product_id)
                prod.stock += item.quantity
                prod.sold_count = max(0, prod.sold_count - item.quantity)
                prod.save(update_fields=['stock', 'sold_count'])
            if hasattr(order, 'payment') and order.payment.status == 'sandbox_authorized':
                order.payment.status = 'refunded'
                order.payment.save(update_fields=['status'])
            msg = f'Order {order.order_number} cancelled and stock restored.'
        else:
            order.status = 'cancellation_requested'
            order.request_reason = reason
            order.save(update_fields=['status', 'request_reason', 'updated_at'])
            msg = f'Cancellation request submitted for {order.order_number}.'

    return Response({'message': msg, 'order': OrderSerializer(order).data})


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def request_return_order_view(request, order_number):
    reason = str(request.data.get('reason', 'Product return requested')).strip()[:300]
    order = Order.objects.filter(order_number=order_number, user=request.user).first()
    if not order:
        return Response({'error': 'Order not found.'}, status=status.HTTP_404_NOT_FOUND)
    if order.status != 'delivered':
        return Response({'error': 'Returns can only be requested for delivered orders.'}, status=status.HTTP_400_BAD_REQUEST)
    order.status = 'return_requested'
    order.request_reason = reason
    order.save(update_fields=['status', 'request_reason', 'updated_at'])
    return Response({'message': f'Return request submitted for {order.order_number}.', 'order': OrderSerializer(order).data})


# ============================================================
# ADMIN ORDER MANAGEMENT (Role Protected)
# ============================================================

@api_view(['GET'])
@permission_classes([permissions.IsAdminUser])
def admin_orders_list_view(request):
    qs = Order.objects.prefetch_related('items').select_related('payment', 'user')
    status_filter = request.query_params.get('status', '').strip()
    if status_filter and status_filter != 'all':
        qs = qs.filter(status=status_filter)
    return Response({'orders': OrderSerializer(qs, many=True).data})


@api_view(['PATCH'])
@permission_classes([permissions.IsAdminUser])
def admin_update_order_status_view(request, order_number):
    new_status = str(request.data.get('status', '')).strip()
    valid_statuses = dict(Order.STATUS_CHOICES)
    if new_status not in valid_statuses:
        return Response({'error': 'Invalid order status.'}, status=status.HTTP_400_BAD_REQUEST)

    with transaction.atomic():
        order = Order.objects.select_for_update().filter(order_number=order_number).first()
        if not order:
            return Response({'error': 'Order not found.'}, status=status.HTTP_404_NOT_FOUND)
        old_status = order.status
        order.status = new_status
        order.save(update_fields=['status', 'updated_at'])

        # Restore stock if transitioning into cancelled/returned from an active status
        if new_status in ('cancelled', 'returned') and old_status not in ('cancelled', 'returned'):
            for item in order.items.select_related('product'):
                prod = Product.objects.select_for_update().get(pk=item.product_id)
                prod.stock += item.quantity
                prod.sold_count = max(0, prod.sold_count - item.quantity)
                prod.save(update_fields=['stock', 'sold_count'])

        if new_status == 'delivered' and hasattr(order, 'payment') and order.payment.status == 'pending':
            order.payment.status = 'paid'
            order.payment.save(update_fields=['status'])

        Notification.objects.create(
            user=order.user,
            title=f'Order {order.order_number} Updated',
            message=f'Your order status changed to "{valid_statuses[new_status]}".',
            notif_type='order',
            link='/orders.html',
        )

    return Response({
        'message': f'Order {order.order_number} updated to {valid_statuses[new_status]}.',
        'order': OrderSerializer(order).data,
    })
