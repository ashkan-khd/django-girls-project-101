from django.urls import path
from . import views

app_name = 'blog'

urlpatterns = [
    # Post list (homepage)
    path('', views.post_list, name='post_list'),

    # Post detail
    path('post/<int:pk>/', views.post_detail, name='post_detail'),

    # Create new post
    path('post/new/', views.post_create, name='post_create'),

    # Edit existing post
    path('post/<int:pk>/edit/', views.post_edit, name='post_edit'),
]
