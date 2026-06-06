from rest_framework import serializers
from .models import Comment
from apps.accounts.serializers import PublicUserSerializer


class ReplySerializer(serializers.ModelSerializer):
    author = PublicUserSerializer(read_only=True)

    class Meta:
        model = Comment
        fields = ('id', 'author', 'content', 'is_deleted', 'created_at', 'updated_at')


class CommentSerializer(serializers.ModelSerializer):
    author = PublicUserSerializer(read_only=True)
    replies = serializers.SerializerMethodField()
    reply_count = serializers.SerializerMethodField()

    class Meta:
        model = Comment
        fields = (
            'id', 'author', 'content', 'parent',
            'replies', 'reply_count',
            'is_deleted', 'created_at', 'updated_at',
        )
        read_only_fields = ('is_deleted',)

    def get_replies(self, obj):
        if obj.get_children().filter(is_deleted=False).exists():
            return ReplySerializer(
                obj.get_children().filter(is_deleted=False),
                many=True,
                context=self.context,
            ).data
        return []

    def get_reply_count(self, obj):
        return obj.get_children().filter(is_deleted=False).count()


class CommentCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Comment
        fields = ('id', 'post', 'parent', 'content')

    def validate(self, attrs):
        parent = attrs.get('parent')
        post = attrs.get('post')
        if parent and parent.post != post:
            raise serializers.ValidationError("Parent comment boshqa postga tegishli!")
        if post.status != 'published' or post.is_deleted:
            raise serializers.ValidationError("Published bo'lmagan postga comment yozmaydi!")
        return attrs

    def create(self, validated_data):
        validated_data['author'] = self.context['request'].user
        return super().create(validated_data)
