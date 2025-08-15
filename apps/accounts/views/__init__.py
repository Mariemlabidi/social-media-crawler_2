from rest_framework import serializers
from ..models import CustomerUser, AccountUser, UserProfile
from .auth import (
    RegisterView,
    LoginView,
    logout_view,
    ChangePasswordView,
    PasswordResetView,
    PasswordResetConfirmView,
    verify_token,
)
from .user import (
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
    CustomerUser,
    CustomerUserUpdateSerializer,
    AccountUser,
    UserLoginSerializer,
    
)
from .profile import (
    ProfileDetailView,
    update_preferences,
    update_social_links,
    profile_completion,
)