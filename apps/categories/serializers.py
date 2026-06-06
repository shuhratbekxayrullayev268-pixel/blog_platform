from rest_framework import serializers
from .models import Category, Tag


class CategorySerializer(serializers.ModelSerializer):
    post_count = serializers.ReadOnlyField()

    class Meta:
        model = Category
        fields = ('id', 'name', 'slug', 'description', 'post_count', 'created_at')
        read_only_fields = ('slug',)


class TagSerializer(serializers.ModelSerializer):
    post_count = serializers.ReadOnlyField()

    class Meta:
        model = Tag
        fields = ('id', 'name', 'slug', 'post_count')
        read_only_fields = ('slug',)
