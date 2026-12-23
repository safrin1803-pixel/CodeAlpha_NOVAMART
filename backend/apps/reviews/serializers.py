from rest_framework import serializers
from .models import Review


class ReviewSerializer(serializers.ModelSerializer):
    author_name = serializers.SerializerMethodField()

    class Meta:
        model = Review
        fields = [
            'id', 'product', 'user', 'author_name', 'rating', 'title',
            'comment', 'is_verified_purchase', 'helpful_count', 'created_at'
        ]
        read_only_fields = ['user', 'is_verified_purchase', 'helpful_count']

    def get_author_name(self, obj):
        return f"{obj.user.first_name} {obj.user.last_name}".strip() or obj.user.username
