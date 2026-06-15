from django.urls import path
from . import views

urlpatterns = [
    path('', views.feed_view, name='feed'),

    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    path('post/<int:pk>/', views.post_detail, name='post_detail'),
    path('post/<int:pk>/like/', views.like_post, name='like_post'),
    path('post/<int:pk>/comment/', views.add_comment, name='add_comment'),
    path('post/<int:pk>/delete/', views.delete_post, name='delete_post'),

    path('explore/', views.explore_view, name='explore'),
    path('notifications/', views.notifications_view, name='notifications'),

    path('profile/edit/', views.edit_profile, name='edit_profile'),
    path('u/<str:username>/', views.profile_view, name='profile'),
    path('u/<str:username>/follow/', views.follow_toggle, name='follow_toggle'),
]
