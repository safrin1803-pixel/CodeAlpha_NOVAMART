from django.db.models import Count, Q, F, ProtectedError
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import api_view, permission_classes
from rest_framework.pagination import PageNumberPagination
from rest_framework.parsers import JSONParser, MultiPartParser, FormParser
from rest_framework.response import Response
from .models import Category, Brand, Product, ProductView
from .serializers import (
    CategorySerializer, BrandSerializer, ProductListSerializer,
    ProductDetailSerializer, ProductAdminWriteSerializer
)


class ProductPagination(PageNumberPagination):
    page_size = 12
    page_size_query_param = 'page_size'
    max_page_size = 48


@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def category_list_view(request):
    qs = Category.objects.annotate(
        product_count=Count('products', filter=Q(products__is_active=True))
    ).order_by('-is_featured', 'name')
    if request.query_params.get('featured') in ('1', 'true'):
        qs = qs.filter(is_featured=True)
    return Response({'categories': CategorySerializer(qs, many=True).data})


@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def brand_list_view(request):
    qs = Brand.objects.annotate(
        product_count=Count('products', filter=Q(products__is_active=True))
    ).order_by('name')
    return Response({'brands': BrandSerializer(qs, many=True).data})


@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def product_list_view(request):
    qs = Product.objects.select_related('category', 'brand').filter(is_active=True)

    q = request.query_params.get('search', '').strip()
    if q:
        qs = qs.filter(
            Q(name__icontains=q) |
            Q(short_description__icontains=q) |
            Q(description__icontains=q) |
            Q(brand__name__icontains=q) |
            Q(category__name__icontains=q) |
            Q(sku__icontains=q)
        )

    cat = request.query_params.get('category', '').strip()
    if cat and cat.lower() != 'all':
        if cat.isdigit():
            qs = qs.filter(category_id=int(cat))
        else:
            qs = qs.filter(category__slug__iexact=cat)

    brand = request.query_params.get('brand', '').strip()
    if brand and brand.lower() != 'all':
        brands_list = [b.strip() for b in brand.split(',') if b.strip()]
        qs = qs.filter(Q(brand__slug__in=brands_list) | Q(brand__name__in=brands_list))

    min_price = request.query_params.get('min_price')
    max_price = request.query_params.get('max_price')
    if min_price:
        try:
            qs = qs.filter(price__gte=float(min_price))
        except ValueError:
            pass
    if max_price:
        try:
            qs = qs.filter(price__lte=float(max_price))
        except ValueError:
            pass

    min_rating = request.query_params.get('min_rating')
    if min_rating:
        try:
            qs = qs.filter(rating__gte=float(min_rating))
        except ValueError:
            pass

    if request.query_params.get('in_stock') in ('1', 'true'):
        qs = qs.filter(stock__gt=0)
    if request.query_params.get('featured') in ('1', 'true'):
        qs = qs.filter(is_featured=True)
    if request.query_params.get('trending') in ('1', 'true'):
        qs = qs.filter(is_trending=True)
    if request.query_params.get('new_arrival') in ('1', 'true'):
        qs = qs.filter(is_new_arrival=True)
    if request.query_params.get('on_sale') in ('1', 'true'):
        qs = qs.filter(discount_percent__gt=0)

    sort = request.query_params.get('sort', 'featured')
    sort_map = {
        'featured': ['-is_featured', '-sold_count', '-id'],
        'price_asc': ['price', 'id'],
        'price_desc': ['-price', 'id'],
        'rating': ['-rating', '-review_count'],
        'bestsellers': ['-sold_count', '-rating'],
        'newest': ['-created_at', '-id'],
        'discount': ['-discount_percent', '-rating'],
    }
    qs = qs.order_by(*sort_map.get(sort, sort_map['featured']))

    paginator = ProductPagination()
    page = paginator.paginate_queryset(qs, request)
    serializer = ProductListSerializer(page, many=True)
    return paginator.get_paginated_response(serializer.data)


@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def product_detail_view(request, identifier):
    qs = Product.objects.select_related('category', 'brand').prefetch_related('gallery_images')
    product = qs.filter(pk=int(identifier)).first() if identifier.isdigit() else qs.filter(slug=identifier).first()
    if not product:
        return Response({'error': 'Product not found.'}, status=status.HTTP_404_NOT_FOUND)

    # Record browsing history for personalized recommendations
    if request.user.is_authenticated:
        ProductView.objects.update_or_create(
            user=request.user, product=product, defaults={'session_key': ''}
        )
    else:
        if not request.session.session_key:
            request.session.create()
        ProductView.objects.update_or_create(
            session_key=request.session.session_key, product=product, user=None
        )

    related = Product.objects.select_related('category', 'brand').filter(
        category=product.category, is_active=True
    ).exclude(pk=product.pk).order_by('-rating', '-sold_count')[:4]

    return Response({
        'product': ProductDetailSerializer(product).data,
        'related': ProductListSerializer(related, many=True).data,
    })


@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def smart_search_view(request):
    q = request.query_params.get('q', '').strip()
    if not q:
        trending = Product.objects.select_related('category', 'brand').filter(
            is_active=True, is_trending=True
        )[:6]
        cats = Category.objects.filter(is_featured=True)[:6]
        return Response({
            'query': '',
            'suggestions': ProductListSerializer(trending, many=True).data,
            'categories': CategorySerializer(cats, many=True).data,
            'no_results': False,
        })

    matches = Product.objects.select_related('category', 'brand').filter(
        is_active=True
    ).filter(
        Q(name__icontains=q) |
        Q(brand__name__icontains=q) |
        Q(category__name__icontains=q) |
        Q(short_description__icontains=q)
    ).order_by('-sold_count', '-rating')[:8]

    cat_matches = Category.objects.filter(name__icontains=q)[:4]
    no_results = not matches.exists()
    recommendations = []
    if no_results:
        recommendations = ProductListSerializer(
            Product.objects.select_related('category', 'brand').filter(is_active=True).order_by('-rating', '-sold_count')[:4],
            many=True
        ).data

    return Response({
        'query': q,
        'suggestions': ProductListSerializer(matches, many=True).data,
        'categories': CategorySerializer(cat_matches, many=True).data,
        'no_results': no_results,
        'recommendations': recommendations,
    })


@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def compare_products_view(request):
    ids_raw = request.query_params.get('ids', '').strip()
    slugs_raw = request.query_params.get('slugs', '').strip()
    qs = Product.objects.select_related('category', 'brand').filter(is_active=True)

    if ids_raw:
        ids = [int(x) for x in ids_raw.split(',') if x.strip().isdigit()][:4]
        products = list(qs.filter(id__in=ids))
    elif slugs_raw:
        slugs = [x.strip() for x in slugs_raw.split(',') if x.strip()][:4]
        products = list(qs.filter(slug__in=slugs))
    else:
        products = list(qs.filter(is_featured=True)[:3])

    all_spec_keys = []
    for p in products:
        for k in (p.specifications or {}).keys():
            if k not in all_spec_keys:
                all_spec_keys.append(k)

    return Response({
        'products': ProductDetailSerializer(products, many=True).data,
        'spec_keys': all_spec_keys,
    })


# ============================================================
# ADMIN PRODUCT / CATEGORY / BRAND MANAGEMENT (Role Protected)
# ============================================================

class AdminProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.select_related('category', 'brand').all().order_by('-updated_at')
    permission_classes = [permissions.IsAdminUser]
    parser_classes = [JSONParser, MultiPartParser, FormParser]
    pagination_class = None

    def get_serializer_class(self):
        if self.action in ('list', 'retrieve'):
            return ProductDetailSerializer
        return ProductAdminWriteSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        product = serializer.save()
        return Response(ProductDetailSerializer(product).data, status=status.HTTP_201_CREATED)

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        product = serializer.save()
        return Response(ProductDetailSerializer(product).data)

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        try:
            self.perform_destroy(instance)
        except ProtectedError:
            return Response(
                {'error': 'Cannot delete this product because it appears in existing orders. Mark it inactive instead.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        return Response(status=status.HTTP_204_NO_CONTENT)


class AdminCategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.annotate(product_count=Count('products')).order_by('name')
    serializer_class = CategorySerializer
    permission_classes = [permissions.IsAdminUser]
    pagination_class = None


class AdminBrandViewSet(viewsets.ModelViewSet):
    queryset = Brand.objects.annotate(product_count=Count('products')).order_by('name')
    serializer_class = BrandSerializer
    permission_classes = [permissions.IsAdminUser]
    pagination_class = None


@api_view(['GET'])
@permission_classes([permissions.IsAdminUser])
def admin_low_stock_view(request):
    items = Product.objects.select_related('category', 'brand').filter(
        stock__lte=F('low_stock_threshold')
    ).order_by('stock')
    return Response({'products': ProductListSerializer(items, many=True).data})
