import secrets
from datetime import timedelta
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.db.models import Count, Sum
from django.middleware.csrf import get_token
from django.utils import timezone
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from apps.cart.models import Cart, CartItem, Wishlist
from apps.orders.models import Order
from .models import Address, CustomerProfile, Notification, PasswordResetToken, NewsletterSubscriber
from .serializers import (
    AddressSerializer, NotificationSerializer, RegisterSerializer, UserSerializer
)


def _merge_session_cart_to_user(request, user):
    session_key = request.session.session_key
    if not session_key:
        return
    session_cart = Cart.objects.filter(session_key=session_key, user__isnull=True).first()
    if not session_cart:
        return
    user_cart, _ = Cart.objects.get_or_create(user=user)
    for item in session_cart.items.select_related('product'):
        existing = CartItem.objects.filter(
            cart=user_cart, product=item.product, variant=item.variant
        ).first()
        if existing:
            existing.quantity = min(item.product.stock or 1, existing.quantity + item.quantity)
            existing.save()
        else:
            CartItem.objects.create(
                cart=user_cart, product=item.product, variant=item.variant,
                quantity=min(item.product.stock or 1, item.quantity)
            )
    session_cart.delete()


@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def csrf_view(request):
    return Response({'csrfToken': get_token(request)})


@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def me_view(request):
    if not request.user.is_authenticated:
        return Response({'authenticated': False, 'user': None})
    CustomerProfile.objects.get_or_create(user=request.user)
    unread_count = Notification.objects.filter(user=request.user, is_read=False).count()
    return Response({
        'authenticated': True,
        'user': UserSerializer(request.user).data,
        'unread_notifications': unread_count,
    })


@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def register_view(request):
    serializer = RegisterSerializer(data=request.data)
    if not serializer.is_valid():
        return Response({'errors': serializer.errors}, status=status.HTTP_400_BAD_REQUEST)
    user = serializer.save()
    Wishlist.objects.get_or_create(user=user)
    Cart.objects.get_or_create(user=user)
    Notification.objects.create(
        user=user,
        title='Welcome to NOVAMART',
        message='Enjoy 10% off your first order with promo code NOVA10.',
        notif_type='promo',
        link='/products.html',
    )
    _merge_session_cart_to_user(request, user)
    login(request, user)
    return Response({
        'message': f'Welcome to NOVAMART, {user.first_name}!',
        'user': UserSerializer(user).data,
    }, status=status.HTTP_201_CREATED)


@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def login_view(request):
    email_or_user = str(request.data.get('email', '')).strip().lower()
    password = str(request.data.get('password', ''))
    if not email_or_user or not password:
        return Response({'error': 'Please enter both email and password.'}, status=status.HTTP_400_BAD_REQUEST)

    user_obj = User.objects.filter(email__iexact=email_or_user).first()
    if not user_obj:
        user_obj = User.objects.filter(username__iexact=email_or_user).first()
    if not user_obj:
        return Response({'error': 'Invalid email or password.'}, status=status.HTTP_401_UNAUTHORIZED)

    user = authenticate(request, username=user_obj.username, password=password)
    if not user:
        return Response({'error': 'Invalid email or password.'}, status=status.HTTP_401_UNAUTHORIZED)

    _merge_session_cart_to_user(request, user)
    login(request, user)
    CustomerProfile.objects.get_or_create(user=user)
    Wishlist.objects.get_or_create(user=user)
    Cart.objects.get_or_create(user=user)
    return Response({
        'message': f'Welcome back, {user.first_name or user.username}!',
        'user': UserSerializer(user).data,
    })


@api_view(['POST'])
def logout_view(request):
    logout(request)
    return Response({'message': 'You have been signed out.'})


@api_view(['PATCH', 'PUT'])
@permission_classes([permissions.IsAuthenticated])
def update_profile_view(request):
    user = request.user
    profile, _ = CustomerProfile.objects.get_or_create(user=user)
    if 'first_name' in request.data:
        user.first_name = str(request.data['first_name']).strip()[:80]
    if 'last_name' in request.data:
        user.last_name = str(request.data['last_name']).strip()[:80]
    user.save()

    if 'phone' in request.data:
        profile.phone = str(request.data['phone']).strip()[:20]
    if 'preferred_categories' in request.data and isinstance(request.data['preferred_categories'], list):
        profile.preferred_categories = request.data['preferred_categories']
    if 'is_newsletter_subscribed' in request.data:
        profile.is_newsletter_subscribed = bool(request.data['is_newsletter_subscribed'])
    profile.save()

    return Response({'message': 'Profile updated successfully.', 'user': UserSerializer(user).data})


@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def forgot_password_request_view(request):
    email = str(request.data.get('email', '')).strip().lower()
    user = User.objects.filter(email__iexact=email).first()
    if not user:
        return Response({
            'message': 'If an account exists with that email, a password reset token has been generated.'
        })
    token = secrets.token_urlsafe(24)
    PasswordResetToken.objects.create(
        user=user,
        token=token,
        expires_at=timezone.now() + timedelta(hours=1),
    )
    # In production, email this token via SMTP/SendGrid. Returned here clearly for local demo workflow.
    return Response({
        'message': 'Password reset token generated (local dev mode — in production this is emailed).',
        'demo_reset_token': token,
    })


@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def reset_password_confirm_view(request):
    token_str = str(request.data.get('token', '')).strip()
    new_password = str(request.data.get('new_password', ''))
    if len(new_password) < 6:
        return Response({'error': 'Password must be at least 6 characters.'}, status=status.HTTP_400_BAD_REQUEST)
    tok = PasswordResetToken.objects.filter(token=token_str, is_used=False).select_related('user').first()
    if not tok or tok.expires_at < timezone.now():
        return Response({'error': 'Invalid or expired reset token.'}, status=status.HTTP_400_BAD_REQUEST)
    tok.user.set_password(new_password)
    tok.user.save()
    tok.is_used = True
    tok.save()
    return Response({'message': 'Your password has been updated. You can now sign in.'})


class AddressViewSet(viewsets.ModelViewSet):
    serializer_class = AddressSerializer
    permission_classes = [permissions.IsAuthenticated]
    pagination_class = None

    def get_queryset(self):
        return Address.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        is_first = not Address.objects.filter(user=self.request.user).exists()
        serializer.save(user=self.request.user, is_default=is_first or serializer.validated_data.get('is_default', False))


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def notifications_view(request):
    items = Notification.objects.filter(user=request.user)[:30]
    return Response({
        'notifications': NotificationSerializer(items, many=True).data,
        'unread_count': Notification.objects.filter(user=request.user, is_read=False).count(),
    })


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def mark_notifications_read_view(request):
    Notification.objects.filter(user=request.user, is_read=False).update(is_read=True)
    return Response({'message': 'All notifications marked as read.'})


@api_view(['POST'])
@permission_classes([permissions.AllowAny])
def newsletter_subscribe_view(request):
    email = str(request.data.get('email', '')).strip().lower()
    if '@' not in email or '.' not in email:
        return Response({'error': 'Please enter a valid email address.'}, status=status.HTTP_400_BAD_REQUEST)
    obj, created = NewsletterSubscriber.objects.get_or_create(email=email)
    if created:
        return Response({'message': 'Subscribed! Use code NOVA10 for 10% off your first order.'}, status=status.HTTP_201_CREATED)
    return Response({'message': "You're already subscribed! Use code NOVA10 anytime."})


@api_view(['GET'])
@permission_classes([permissions.IsAdminUser])
def admin_customers_view(request):
    customers = User.objects.filter(is_staff=False).annotate(
        order_count=Count('orders'),
        total_spent=Sum('orders__total_amount'),
    ).order_by('-date_joined')
    data = []
    for u in customers:
        profile = getattr(u, 'profile', None)
        recent_orders = list(
            Order.objects.filter(user=u).values('order_number', 'status', 'total_amount', 'created_at')[:5]
        )
        data.append({
            'id': u.id,
            'username': u.username,
            'full_name': f"{u.first_name} {u.last_name}".strip() or u.username,
            'email': u.email,
            'phone': profile.phone if profile else '',
            'is_active': u.is_active,
            'date_joined': u.date_joined,
            'order_count': u.order_count or 0,
            'total_spent': str(u.total_spent or '0.00'),
            'recent_orders': recent_orders,
        })
    return Response({'customers': data})


@api_view(['POST'])
@permission_classes([permissions.IsAdminUser])
def admin_toggle_customer_view(request, user_id):
    u = User.objects.filter(pk=user_id, is_staff=False).first()
    if not u:
        return Response({'error': 'Customer not found.'}, status=status.HTTP_404_NOT_FOUND)
    u.is_active = not u.is_active
    u.save()
    return Response({'message': f"Account {'activated' if u.is_active else 'deactivated'}.", 'is_active': u.is_active})
