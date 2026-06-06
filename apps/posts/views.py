from rest_framework import generics, permissions, status, filters
from rest_framework.views import APIView
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django.utils import timezone
from django.shortcuts import get_object_or_404

from .models import Post, PostView
from .serializers import (
    PostListSerializer, PostDetailSerializer,
    PostCreateUpdateSerializer, MyPostSerializer,
)
from .filters import PostFilter
from .permissions import IsAuthorOrReadOnly


def get_client_ip(request):
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        return x_forwarded_for.split(',')[0]
    return request.META.get('REMOTE_ADDR', '0.0.0.0')


class PostListView(generics.ListAPIView):
    """
    Barcha published postlarni ko'rish.
    Search: ?search=keyword
    Filter: ?category=slug&tag=slug&author=username&status=published
    Sort: ?ordering=-created_at|-view_count|-like_count
    """
    serializer_class = PostListSerializer
    permission_classes = [permissions.AllowAny]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = PostFilter
    search_fields = ['title', 'content', 'author__username', 'tags__name']
    ordering_fields = ['created_at', 'view_count', 'published_at']
    ordering = ['-created_at']

    def get_queryset(self):
        return Post.objects.filter(
            status=Post.STATUS_PUBLISHED,
            is_deleted=False,
        ).select_related('author', 'category').prefetch_related('tags', 'likes', 'bookmarks')


class PostCreateView(generics.CreateAPIView):
    """Yangi post yaratish"""
    serializer_class = PostCreateUpdateSerializer
    permission_classes = [permissions.IsAuthenticated]


class PostDetailView(generics.RetrieveAPIView):
    """Postni ko'rish + view count"""
    serializer_class = PostDetailSerializer
    permission_classes = [permissions.AllowAny]
    lookup_field = 'slug'

    def get_queryset(self):
        user = self.request.user
        qs = Post.objects.filter(is_deleted=False).select_related('author', 'category').prefetch_related('tags')

        if user.is_authenticated:
            # Author o'z draft/archived postini ko'ra oladi
            return qs.filter(
                models.Q(status=Post.STATUS_PUBLISHED) |
                models.Q(author=user)
            )
        return qs.filter(status=Post.STATUS_PUBLISHED)

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        # View count tracking
        ip = get_client_ip(request)
        _, created = PostView.objects.get_or_create(
            post=instance,
            ip_address=ip,
            defaults={'user': request.user if request.user.is_authenticated else None},
        )
        if created:
            Post.objects.filter(pk=instance.pk).update(view_count=models.F('view_count') + 1)
            instance.refresh_from_db()

        serializer = self.get_serializer(instance)
        return Response(serializer.data)


# Circular import fix
from django.db import models


class PostUpdateView(generics.UpdateAPIView):
    """Post tahrirlash — faqat muallif"""
    serializer_class = PostCreateUpdateSerializer
    permission_classes = [permissions.IsAuthenticated, IsAuthorOrReadOnly]
    lookup_field = 'slug'

    def get_queryset(self):
        return Post.objects.filter(author=self.request.user, is_deleted=False)


class PostDeleteView(APIView):
    """Post o'chirish (soft delete) — faqat muallif"""
    permission_classes = [permissions.IsAuthenticated]

    def delete(self, request, slug):
        post = get_object_or_404(Post, slug=slug, author=request.user, is_deleted=False)
        post.soft_delete()
        return Response({'message': "Post o'chirildi (tiklash mumkin)"}, status=status.HTTP_200_OK)


class PostRestoreView(APIView):
    """O'chirilgan postni tiklash"""
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, slug):
        post = get_object_or_404(Post, slug=slug, author=request.user, is_deleted=True)
        post.restore()
        return Response({'message': 'Post tiklandi!'})


class MyPostsView(generics.ListAPIView):
    """Foydalanuvchi o'z postlarini ko'radi (barcha statuslar)"""
    serializer_class = MyPostSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['title']
    ordering_fields = ['created_at', 'view_count', 'status']
    ordering = ['-created_at']

    def get_queryset(self):
        qs = Post.objects.filter(author=self.request.user)
        show_deleted = self.request.query_params.get('deleted', 'false').lower() == 'true'
        if show_deleted:
            return qs.filter(is_deleted=True)
        return qs.filter(is_deleted=False)


class WriterAnalyticsView(APIView):
    """Writer uchun analytics"""
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        user = request.user
        posts = Post.objects.filter(author=user, is_deleted=False)

        total_posts = posts.count()
        published_posts = posts.filter(status=Post.STATUS_PUBLISHED).count()
        draft_posts = posts.filter(status=Post.STATUS_DRAFT).count()
        archived_posts = posts.filter(status=Post.STATUS_ARCHIVED).count()
        total_views = sum(p.view_count for p in posts)
        total_likes = sum(p.like_count for p in posts)
        total_comments = sum(p.comment_count for p in posts)
        total_bookmarks = sum(p.bookmark_count for p in posts)

        # Top 5 posts by views
        top_posts = posts.filter(status=Post.STATUS_PUBLISHED).order_by('-view_count')[:5]
        top_posts_data = [
            {
                'id': p.id,
                'title': p.title,
                'slug': p.slug,
                'view_count': p.view_count,
                'like_count': p.like_count,
            }
            for p in top_posts
        ]

        return Response({
            'overview': {
                'total_posts': total_posts,
                'published': published_posts,
                'draft': draft_posts,
                'archived': archived_posts,
            },
            'engagement': {
                'total_views': total_views,
                'total_likes': total_likes,
                'total_comments': total_comments,
                'total_bookmarks': total_bookmarks,
            },
            'top_posts': top_posts_data,
        })
