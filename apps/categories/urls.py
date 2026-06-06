from django.urls import path
from . import views

urlpatterns = [
    path('',                views.CategoryListCreateView.as_view(), name='category_list'),
    path('<slug:slug>/',    views.CategoryDetailView.as_view(),     name='category_detail'),
    path('tags/',           views.TagListCreateView.as_view(),      name='tag_list'),
    path('tags/<slug:slug>/', views.TagDetailView.as_view(),        name='tag_detail'),
]
