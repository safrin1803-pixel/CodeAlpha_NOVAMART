from decimal import Decimal
from django.db.models import Avg, Count
from rest_framework import permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from apps.orders.models import OrderItem
from apps.products.models import Product
from .models import Review
from .serializers import ReviewSerializer


def _recalc_product_rating(product):
    stats = Review.objects.filter(product=product).aggregate(avg=Avg('rating'), cnt=Count('id'))
    product.rating = Decimal(str(round(stats['avg'] or 0, 2)))
    product.review_count = stats['cnt'] or 0
    product.save(update_fields=['rating', 'review_count'])


@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def product_reviews_view(request, product_id):
    reviews = Review.objects.filter(product_id=product_id).select_related('user')
    return Response({'reviews': ReviewSerializer(reviews, many=True).data})


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def create_review_view(request, product_id):
    product = Product.objects.filter(pk=product_id, is_active=True).first()
    if not product:
        return Response({'error': 'Product not found.'}, status=status.HTTP_404_NOT_FOUND)

    try:
        rating = int(request.data.get('rating', 0))
    except (TypeError, ValueError):
        return Response({'error': 'Rating must be an integer between 1 and 5.'}, status=status.HTTP_400_BAD_REQUEST)
    if rating < 1 or rating > 5:
        return Response({'error': 'Rating must be between 1 and 5.'}, status=status.HTTP_400_BAD_REQUEST)

    title = str(request.data.get('title', '')).strip()
    comment = str(request.data.get('comment', '')).strip()
    if len(title) < 3:
        return Response({'error': 'Please enter a review headline (min 3 characters).'}, status=status.HTTP_400_BAD_REQUEST)
    if len(comment) < 10:
        return Response({'error': 'Please write a more detailed review (min 10 characters).'}, status=status.HTTP_400_BAD_REQUEST)

    is_verified = OrderItem.objects.filter(
        order__user=request.user,
        product=product,
        order__status__in=('confirmed', 'processing', 'shipped', 'delivered'),
    ).exists()

    review, created = Review.objects.update_or_create(
        product=product,
        user=request.user,
        defaults={
            'rating': rating,
            'title': title[:150],
            'comment': comment[:1500],
            'is_verified_purchase': is_verified,
        },
    )
    _recalc_product_rating(product)

    return Response({
        'message': 'Review published!' if created else 'Your review has been updated!',
        'review': ReviewSerializer(review).data,
        'product_rating': str(product.rating),
        'review_count': product.review_count,
    }, status=status.HTTP_201_CREATED if created else status.HTTP_200_OK)
