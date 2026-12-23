from rest_framework import serializers
from .models import Category, Brand, Product, ProductImage


class CategorySerializer(serializers.ModelSerializer):
    product_count = serializers.IntegerField(read_only=True, default=0)

    class Meta:
        model = Category
        fields = ['id', 'name', 'slug', 'description', 'image_url', 'icon', 'is_featured', 'product_count']


class BrandSerializer(serializers.ModelSerializer):
    product_count = serializers.IntegerField(read_only=True, default=0)

    class Meta:
        model = Brand
        fields = ['id', 'name', 'slug', 'description', 'country', 'product_count']


class ProductImageSerializer(serializers.ModelSerializer):
    url = serializers.CharField(read_only=True)

    class Meta:
        model = ProductImage
        fields = ['id', 'url', 'alt_text', 'sort_order']


class ProductListSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source='category.name', read_only=True)
    category_slug = serializers.CharField(source='category.slug', read_only=True)
    brand_name = serializers.CharField(source='brand.name', read_only=True)
    effective_price = serializers.DecimalField(max_digits=12, decimal_places=2, read_only=True)
    image_url = serializers.CharField(source='image_display_url', read_only=True)
    stock_status = serializers.CharField(read_only=True)

    class Meta:
        model = Product
        fields = [
            'id', 'name', 'slug', 'sku', 'category', 'category_name', 'category_slug',
            'brand', 'brand_name', 'short_description', 'price', 'discount_percent',
            'effective_price', 'stock', 'low_stock_threshold', 'stock_status',
            'image_url', 'variants', 'rating', 'review_count', 'sold_count',
            'is_featured', 'is_trending', 'is_new_arrival', 'is_active', 'created_at',
        ]


class ProductDetailSerializer(ProductListSerializer):
    gallery = ProductImageSerializer(source='gallery_images', many=True, read_only=True)

    class Meta(ProductListSerializer.Meta):
        fields = ProductListSerializer.Meta.fields + ['description', 'specifications', 'features', 'gallery']


class ProductAdminWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = [
            'id', 'name', 'slug', 'sku', 'category', 'brand', 'short_description',
            'description', 'price', 'discount_percent', 'stock', 'low_stock_threshold',
            'specifications', 'features', 'variants', 'primary_image', 'primary_image_url',
            'is_featured', 'is_trending', 'is_new_arrival', 'is_active',
        ]
