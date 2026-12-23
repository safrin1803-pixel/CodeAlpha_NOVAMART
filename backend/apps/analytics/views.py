from datetime import timedelta
from decimal import Decimal
from django.contrib.auth.models import User
from django.db.models import Sum, Count, F
from django.db.models.functions import TruncDate
from django.utils import timezone
from rest_framework import permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from apps.orders.models import Order, OrderItem
from apps.products.models import Product


@api_view(['GET'])
@permission_classes([permissions.IsAdminUser])
def admin_analytics_overview_view(request):
    active_orders = Order.objects.exclude(status__in=('cancelled', 'returned'))
    total_revenue = active_orders.aggregate(total=Sum('total_amount'))['total'] or Decimal('0.00')
    total_orders = Order.objects.count()
    pending_orders = Order.objects.filter(
        status__in=('pending', 'confirmed', 'processing', 'cancellation_requested', 'return_requested')
    ).count()
    total_customers = User.objects.filter(is_staff=False).count()
    total_products = Product.objects.filter(is_active=True).count()
    low_stock_count = Product.objects.filter(is_active=True, stock__lte=F('low_stock_threshold')).count()

    # Sales trend (last 30 days)
    since = timezone.now() - timedelta(days=30)
    daily_sales = list(
        active_orders.filter(created_at__gte=since)
        .annotate(day=TruncDate('created_at'))
        .values('day')
        .annotate(revenue=Sum('total_amount'), orders=Count('id'))
        .order_by('day')
    )
    sales_labels = [row['day'].strftime('%d %b') for row in daily_sales]
    sales_values = [float(row['revenue'] or 0) for row in daily_sales]
    order_trend_values = [row['orders'] for row in daily_sales]

    # Revenue by category
    cat_perf = list(
        OrderItem.objects.exclude(order__status__in=('cancelled', 'returned'))
        .values('product__category__name')
        .annotate(revenue=Sum('line_total'), units=Sum('quantity'))
        .order_by('-revenue')
    )
    category_chart = {
        'labels': [c['product__category__name'] or 'Other' for c in cat_perf],
        'values': [float(c['revenue'] or 0) for c in cat_perf],
        'units': [c['units'] or 0 for c in cat_perf],
    }

    # Top-selling products
    top_products = list(
        Product.objects.filter(is_active=True)
        .select_related('category', 'brand')
        .order_by('-sold_count', '-rating')[:6]
        .values('id', 'name', 'category__name', 'brand__name', 'price', 'sold_count', 'stock', 'rating')
    )

    # Order status distribution
    status_counts = list(
        Order.objects.values('status').annotate(count=Count('id')).order_by('-count')
    )
    status_labels_map = dict(Order.STATUS_CHOICES)
    status_chart = {
        'labels': [status_labels_map.get(s['status'], s['status']) for s in status_counts],
        'values': [s['count'] for s in status_counts],
    }

    return Response({
        'kpis': {
            'total_revenue': str(total_revenue),
            'total_orders': total_orders,
            'pending_orders': pending_orders,
            'total_customers': total_customers,
            'total_products': total_products,
            'low_stock_count': low_stock_count,
        },
        'sales_trend': {
            'labels': sales_labels,
            'revenue': sales_values,
            'orders': order_trend_values,
        },
        'category_performance': category_chart,
        'order_status_distribution': status_chart,
        'top_products': top_products,
    })
