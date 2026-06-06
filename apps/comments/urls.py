from django.urls import path
from . import views

urlpatterns = [
    path('post/<int:post_id>/',    views.PostCommentsView.as_view(),    name='post_comments'),
    path('create/',                views.CommentCreateView.as_view(),   name='comment_create'),
    path('<int:pk>/',              views.CommentUpdateDeleteView.as_view(), name='comment_detail'),
]
