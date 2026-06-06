from rest_framework import serializers
from django.utils import timezone
import markdown
import bleach

from .models import Post
from apps.categories.serializers import CategorySerializer, TagSerializer
from apps.accounts.serializers import PublicUserSerializer


ALLOWED_TAGS = bleach.sanitizer.ALLOWED_TAGS | {
    'p', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6',
    'pre', 'code', 'blockquote', 'img', 'hr', 'br',
    'ul', 'ol', 'li', 'table', 'thead', 'tbody', 'tr', 'th', 'td',
}
ALLOWED_ATTRS = {**bleach.sanitizer.ALLOWED_ATTRIBUTES, 'img': ['src', 'alt', 'title']}


def render_markdown(text):
    html = markdown.markdown(text, extensions=['fenced_code', 'tables', 'nl2br', 'toc'])
    return bleach.clean(html, tags=ALLOWED_TAGS, attributes=ALLOWED_ATTRS)


class PostListSerializer(serializers.ModelSerializer):
    author = PublicUserSerializer(read_only=True)
    category = CategorySerializer(read_only=True)
    tags = TagSerializer(many=True, read_only=True)
    like_count = serializers.ReadOnlyField()
    dislike_count = serializers.ReadOnlyField()
    comment_count = serializers.ReadOnlyField()
    is_liked = serializers.SerializerMethodField()
    is_bookmarked = serializers.SerializerMethodField()

    class Meta:
        model = Post
        fields = (
            'id', 'title', 'slug', 'excerpt', 'cover_image',
            'author', 'category', 'tags', 'status',
            'view_count', 'like_count', 'dislike_count', 'comment_count',
            'is_liked', 'is_bookmarked',
            'created_at', 'published_at',
        )

    def get_is_liked(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            like = obj.likes.filter(user=request.user).first()
            if like:
                return True if like.is_like else False
        return None

    def get_is_bookmarked(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.bookmarks.filter(user=request.user).exists()
        return False


class PostDetailSerializer(PostListSerializer):
    content_html = serializers.SerializerMethodField()

    class Meta(PostListSerializer.Meta):
        fields = PostListSerializer.Meta.fields + ('content', 'content_html', 'updated_at')

    def get_content_html(self, obj):
        return render_markdown(obj.content)


class PostCreateUpdateSerializer(serializers.ModelSerializer):
    tags = serializers.ListField(
        child=serializers.CharField(),
        write_only=True,
        required=False,
    )
    tag_list = TagSerializer(source='tags', many=True, read_only=True)

    class Meta:
        model = Post
        fields = (
            'id', 'title', 'content', 'excerpt', 'cover_image',
            'category', 'tags', 'tag_list', 'status',
        )

    def validate_tags(self, value):
        from apps.categories.models import Tag
        from django.utils.text import slugify
        tags = []
        for tag_name in value:
            tag, _ = Tag.objects.get_or_create(
                slug=slugify(tag_name),
                defaults={'name': tag_name},
            )
            tags.append(tag)
        return tags

    def create(self, validated_data):
        tags = validated_data.pop('tags', [])
        validated_data['author'] = self.context['request'].user
        post = Post.objects.create(**validated_data)
        if tags:
            post.tags.set(tags)
        return post

    def update(self, instance, validated_data):
        tags = validated_data.pop('tags', None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        if tags is not None:
            instance.tags.set(tags)
        return instance


class MyPostSerializer(serializers.ModelSerializer):
    like_count = serializers.ReadOnlyField()
    comment_count = serializers.ReadOnlyField()
    bookmark_count = serializers.ReadOnlyField()

    class Meta:
        model = Post
        fields = (
            'id', 'title', 'slug', 'status', 'is_deleted',
            'view_count', 'like_count', 'comment_count', 'bookmark_count',
            'created_at', 'published_at',
        )
