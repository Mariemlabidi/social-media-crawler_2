from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    # Auth views
    RegisterView,
    LoginView,
    logout_view,
    ChangePasswordView,
    PasswordResetView,
    PasswordResetConfirmView,
    verify_token,
    
    # User views
    UserProfileView,
    UserAccountView,
    UserListView,
    UserDetailView,
    activate_account,
    admin_activate_user,
    admin_suspend_user,
    user_stats,
    deactivate_account,
    upload_avatar,
    remove_avatar,
    admin_stats,
    
    # Profile views
    ProfileDetailView,
    update_preferences,
    update_social_links,
    profile_completion,
)

app_name = 'accounts'

# URLs d'authentification
auth_patterns = [
    path('register/', RegisterView.as_view(), name='register'),
    path('login/', LoginView.as_view(), name='login'),
    path('logout/', logout_view, name='logout'),
    path('change-password/', ChangePasswordView.as_view(), name='change_password'),
    path('password-reset/', PasswordResetView.as_view(), name='password_reset'),
    path('password-reset-confirm/<str:uid>/<str:token>/', 
         PasswordResetConfirmView.as_view(), name='password_reset_confirm'),
    path('verify-token/', verify_token, name='verify_token'),
]

# URLs de profil utilisateur
profile_patterns = [
    path('profile/', UserProfileView.as_view(), name='user_profile'),
    path('profile/detail/', ProfileDetailView.as_view(), name='profile_detail'),
    path('profile/completion/', profile_completion, name='profile_completion'),
    path('profile/preferences/', update_preferences, name='update_preferences'),
    path('profile/social-links/', update_social_links, name='update_social_links'),
    path('avatar/upload/', upload_avatar, name='upload_avatar'),
    path('avatar/remove/', remove_avatar, name='remove_avatar'),
]

# URLs de compte utilisateur
account_patterns = [
    path('account/', UserAccountView.as_view(), name='user_account'),
    path('account/activate/', activate_account, name='activate_account'),
    path('account/deactivate/', deactivate_account, name='deactivate_account'),
    path('account/stats/', user_stats, name='user_stats'),
]

# URLs d'administration
admin_patterns = [
    path('admin/users/', UserListView.as_view(), name='admin_user_list'),
    path('admin/users/<int:pk>/', UserDetailView.as_view(), name='admin_user_detail'),
    path('admin/users/<int:user_id>/activate/', admin_activate_user, name='admin_activate_user'),
    path('admin/users/<int:user_id>/suspend/', admin_suspend_user, name='admin_suspend_user'),
    path('admin/stats/', admin_stats, name='admin_stats'),
]

# URLs principales
urlpatterns = [
    # Auth
    path('auth/', include(auth_patterns)),
    
    # Profile
    path('Profile/', include(profile_patterns)),
    
    # Account
    path('Account/', include(account_patterns)),
    
    # Admin
    path('Ad/', include(admin_patterns)),
]