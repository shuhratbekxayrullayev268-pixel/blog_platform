import django_filters
from .models import Post


class PostFilter(django_filters.FilterSet):
    title = django_filters.CharFilter(lookup_expr='icontains')
    content = django_filters.CharFilter(lookup_expr='icontains')
    author = django_filters.CharFilter(field_name='author__username', lookup_expr='icontains')
    tag = django_filters.CharFilter(field_name='tags__slug', lookup_expr='exact')
    category = django_filters.CharFilter(field_name='category__slug', lookup_expr='exact')
    status = django_filters.ChoiceFilter(choices=Post.STATUS_CHOICES)
    created_after = django_filters.DateFilter(field_name='created_at', lookup_expr='gte')
    created_before = django_filters.DateFilter(field_name='created_at', lookup_expr='lte')

    class Meta:
        model = Post
        fields = ['title', 'content', 'author', 'tag', 'category', 'status']
