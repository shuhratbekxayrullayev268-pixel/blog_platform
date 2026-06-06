from django.urls import path
from . import views

urlpatterns = [
    # Public
    path('',                        views.PostListView.as_view(),      name='post_list'),
    path('create/',                 views.PostCreateView.as_view(),    name='post_create'),
    path('<slug:slug>/',            views.PostDetailView.as_view(),    name='post_detail'),
    path('<slug:slug>/edit/',       views.PostUpdateView.as_view(),    name='post_update'),
    path('<slug:slug>/delete/',     views.PostDeleteView.as_view(),    name='post_delete'),
    path('<slug:slug>/restore/',    views.PostRestoreView.as_view(),   name='post_restore'),

    # My posts & analytics
    path('me/posts/',               views.MyPostsView.as_view(),       name='my_posts'),
    path('me/analytics/',           views.WriterAnalyticsView.as_view(), name='analytics'),
]
