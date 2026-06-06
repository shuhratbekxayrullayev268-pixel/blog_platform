from django.contrib import admin
from .models import Post, PostView


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'category', 'status', 'view_count', 'is_deleted', 'created_at')
    list_filter = ('status', 'is_deleted', 'category')
    search_fields = ('title', 'content', 'author__email')
    prepopulated_fields = {'slug': ('title',)}
    filter_horizontal = ('tags',)
    readonly_fields = ('view_count', 'created_at', 'updated_at', 'published_at', 'deleted_at')
    actions = ['soft_delete', 'restore', 'publish', 'archive']

    def soft_delete(self, request, queryset):
        for post in queryset:
            post.soft_delete()
    soft_delete.short_description = "Soft delete selected posts"

    def restore(self, request, queryset):
        for post in queryset:
            post.restore()
    restore.short_description = "Restore selected posts"

    def publish(self, request, queryset):
        queryset.update(status=Post.STATUS_PUBLISHED)
    publish.short_description = "Publish selected posts"

    def archive(self, request, queryset):
        queryset.update(status=Post.STATUS_ARCHIVED)
    archive.short_description = "Archive selected posts"


@admin.register(PostView)
class PostViewAdmin(admin.ModelAdmin):
    list_display = ('post', 'ip_address', 'user', 'viewed_at')
    readonly_fields = ('viewed_at',)
