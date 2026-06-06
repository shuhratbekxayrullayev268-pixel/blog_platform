from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import permissions, status, generics
from django.shortcuts import get_object_or_404

from .models import PostLike, Bookmark
from apps.posts.models import Post
from apps.posts.serializers import PostListSerializer


class LikeDislikeView(APIView):
    """
    POST /api/v1/posts/<slug>/like/   → Like
    POST /api/v1/posts/<slug>/dislike/ → Dislike
    Qayta bosilsa — olib tashlaydi (toggle)
    """
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, slug, action):
        post = get_object_or_404(Post, slug=slug, status=Post.STATUS_PUBLISHED, is_deleted=False)
        is_like = (action == 'like')

        existing = PostLike.objects.filter(post=post, user=request.user).first()

        if existing:
            if existing.is_like == is_like:
                # Olib tashlash (toggle off)
                existing.delete()
                return Response({
                    'status': 'removed',
                    'like_count': post.like_count,
                    'dislike_count': post.dislike_count,
                })
            else:
                # O'zgartirish
                existing.is_like = is_like
                existing.save()
                return Response({
                    'status': 'changed',
                    'action': action,
                    'like_count': post.like_count,
                    'dislike_count': post.dislike_count,
                })
        else:
            PostLike.objects.create(post=post, user=request.user, is_like=is_like)
            return Response({
                'status': 'added',
                'action': action,
                'like_count': post.like_count,
                'dislike_count': post.dislike_count,
            }, status=status.HTTP_201_CREATED)


class BookmarkToggleView(APIView):
    """Postni saqlash/o'chirish toggle"""
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, slug):
        post = get_object_or_404(Post, slug=slug, status=Post.STATUS_PUBLISHED, is_deleted=False)
        bookmark, created = Bookmark.objects.get_or_create(post=post, user=request.user)

        if not created:
            bookmark.delete()
            return Response({'status': 'removed', 'bookmarked': False})

        return Response({'status': 'added', 'bookmarked': True}, status=status.HTTP_201_CREATED)


class MyBookmarksView(generics.ListAPIView):
    """Foydalanuvchining saqlangan postlari"""
    serializer_class = PostListSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        bookmarked_ids = Bookmark.objects.filter(
            user=self.request.user
        ).values_list('post_id', flat=True)

        return Post.objects.filter(
            id__in=bookmarked_ids,
            status=Post.STATUS_PUBLISHED,
            is_deleted=False,
        ).select_related('author', 'category').prefetch_related('tags', 'likes', 'bookmarks')
