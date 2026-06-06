from django.urls import path
from . import views

urlpatterns = [
    path('posts/<slug:slug>/like/',     views.LikeDislikeView.as_view(), {'action': 'like'},    name='post_like'),
    path('posts/<slug:slug>/dislike/',  views.LikeDislikeView.as_view(), {'action': 'dislike'}, name='post_dislike'),
    path('posts/<slug:slug>/bookmark/', views.BookmarkToggleView.as_view(), name='post_bookmark'),
    path('me/bookmarks/',               views.MyBookmarksView.as_view(),    name='my_bookmarks'),
]
