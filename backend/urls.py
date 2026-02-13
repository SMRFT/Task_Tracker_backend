from django.urls import path
from . import views

urlpatterns = [
    path('boards/', views.board_list),
    path('boards/<int:pk>/', views.board_detail),
    path('cards/', views.card_list),
    path('cards/<int:pk>/', views.card_detail),
    path('notifications/', views.notification_list),
    path('notifications/<int:pk>/', views.notification_detail),
    path('profiles/', views.profile_list),
]
