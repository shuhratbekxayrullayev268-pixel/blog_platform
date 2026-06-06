from rest_framework import generics, permissions, status
from rest_framework.views import APIView
from rest_framework.response import Response
from django.shortcuts import get_object_or_404

from .models import Comment
from .serializers import CommentSerializer, CommentCreateSerializer


class PostCommentsView(generics.ListAPIView):
    """Post commentlarini ko'rish (faqat root comments, replies nested)"""
    serializer_class = CommentSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        return Comment.objects.root_nodes().filter(
            post_id=self.kwargs['post_id'],
            is_deleted=False,
        )


class CommentCreateView(generics.CreateAPIView):
    """Comment qo'shish"""
    serializer_class = CommentCreateSerializer
    permission_classes = [permissions.IsAuthenticated]


class CommentUpdateDeleteView(APIView):
    """Comment tahrirlash va soft delete"""
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self, pk, user):
        return get_object_or_404(Comment, pk=pk, author=user, is_deleted=False)

    def patch(self, request, pk):
        comment = self.get_object(pk, request.user)
        content = request.data.get('content', '').strip()
        if not content:
            return Response({'error': 'Content bo\'sh bo\'lishi mumkin emas!'}, status=status.HTTP_400_BAD_REQUEST)
        comment.content = content
        comment.save(update_fields=['content', 'updated_at'])
        return Response(CommentSerializer(comment, context={'request': request}).data)

    def delete(self, request, pk):
        comment = self.get_object(pk, request.user)
        comment.soft_delete()
        return Response({'message': "Comment o'chirildi!"}, status=status.HTTP_200_OK)
