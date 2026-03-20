from django.urls import path
from .views import (
    PredictAPIView, PredictionHistoryAPIView, HealthCheckAPIView,
    RegisterAPIView, LoginAPIView, DataItemListAPIView, DataItemDetailAPIView,
    NotificationsAPIView, UserListAPIView
)

urlpatterns = [
    path('predict/', PredictAPIView.as_view(), name='predict'),
    path('history/', PredictionHistoryAPIView.as_view(), name='history'),
    path('health/', HealthCheckAPIView.as_view(), name='health'),
    
    # Auth
    path('auth/register', RegisterAPIView.as_view(), name='register'),
    path('auth/login', LoginAPIView.as_view(), name='login'),
    
    # Data Manager
    path('data/', DataItemListAPIView.as_view(), name='data-list'),
    path('data/<int:pk>/', DataItemDetailAPIView.as_view(), name='data-detail'),
    
    # Analytics / Notifications
    path('notifications/', NotificationsAPIView.as_view(), name='notifications'),
    path('users/', UserListAPIView.as_view(), name='users'),
]
