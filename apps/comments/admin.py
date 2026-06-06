from django.contrib import admin
from mptt.admin import MPTTModelAdmin
from .models import Comment


@admin.register(Comment)
class CommentAdmin(MPTTModelAdmin):
    list_display = ('author', 'post', 'parent', 'is_deleted', 'created_at')
    list_filter = ('is_deleted',)
    search_fields = ('content', 'author__username')
    readonly_fields = ('created_at', 'updated_at', 'deleted_at')
