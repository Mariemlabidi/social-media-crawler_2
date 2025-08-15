from django.urls import path
from . import views

urlpatterns = [
    # Authentication
    path('auth/login/', views.LoginView.as_view()),
    path('auth/register/', views.RegisterView.as_view()),
    
    # OAuth Connections
    path('oauth/connect/<str:platform>/', views.ConnectPlatformView.as_view()),
    path('oauth/disconnect/<str:platform>/', views.DisconnectPlatformView.as_view()),
    path('oauth/status/', views.ConnectionStatusView.as_view()),
    
    # Data Endpoints
    path('posts/', views.PostListView.as_view()),
    path('posts/<str:platform>/', views.PlatformPostsView.as_view()),
    path('analytics/overview/', views.AnalyticsOverviewView.as_view()),
    path('analytics/performance/', views.PerformanceAnalyticsView.as_view()),
    
    # Manual Refresh
    path('refresh/<str:platform>/', views.RefreshPlatformDataView.as_view()),
]
