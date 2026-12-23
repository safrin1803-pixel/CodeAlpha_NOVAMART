from rest_framework import serializers
from apps.payments.models import Payment
from .models import Order, OrderItem


class OrderItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderItem
        fields = [
            'id', 'product', 'product_name', 'product_sku', 'product_image',
            'variant', 'unit_price', 'quantity', 'line_total'
        ]


class PaymentSerializer(serializers.ModelSerializer):
    status_display = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model = Payment
        fields = ['transaction_ref', 'method', 'amount', 'currency', 'status', 'status_display', 'is_sandbox', 'created_at']


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    payment = PaymentSerializer(read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    payment_method_display = serializers.CharField(source='get_payment_method_display', read_only=True)
    customer_email = serializers.CharField(source='user.email', read_only=True)
    customer_name = serializers.SerializerMethodField()

    class Meta:
        model = Order
        fields = [
            'id', 'order_number', 'user', 'customer_name', 'customer_email',
            'status', 'status_display', 'payment_method', 'payment_method_display',
            'coupon_code', 'subtotal', 'discount_amount', 'delivery_charge', 'total_amount',
            'shipping_name', 'shipping_phone', 'shipping_street', 'shipping_city',
            'shipping_state', 'shipping_postal_code', 'shipping_country',
            'customer_note', 'request_reason', 'tracking_number',
            'items', 'payment', 'created_at', 'updated_at',
        ]

    def get_customer_name(self, obj):
        return f"{obj.user.first_name} {obj.user.last_name}".strip() or obj.user.username
