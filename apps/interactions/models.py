from django.db import models
from django.conf import settings


class PostLike(models.Model):
    """Like yoki Dislike (is_like=True → like, is_like=False → dislike)"""
    post = models.ForeignKey('posts.Post', on_delete=models.CASCADE, related_name='likes')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='likes')
    is_like = models.BooleanField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('post', 'user')

    def __str__(self):
        action = 'Liked' if self.is_like else 'Disliked'
        return f"{self.user.username} {action} '{self.post.title}'"


class Bookmark(models.Model):
    """Post saqlash"""
    post = models.ForeignKey('posts.Post', on_delete=models.CASCADE, related_name='bookmarks')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='bookmarks')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('post', 'user')
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} bookmarked '{self.post.title}'"
