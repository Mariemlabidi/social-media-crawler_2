from rest_framework import serializers
from ..models import userProfile, customerUser
from .user_serializers import * 


class UserProfileSerializer(serializers.ModelSerializer):
    """Serializer pour UserProfile"""
    
    class Meta:
        model = userProfile
        fields = (
            'date_of_birth', 'gender', 'job_title', 'experience_years',
            'skills', 'website', 'linkedin', 'twitter', 'language',
            'timezone', 'notifications_enabled', 'created_at', 'updated_at'
        )
        read_only_fields = ('created_at', 'updated_at')


class UserProfileUpdateSerializer(serializers.ModelSerializer):
    """Serializer pour mettre à jour UserProfile"""
    
    class Meta:
        model = userProfile
        fields = (
            'date_of_birth', 'gender', 'job_title', 'experience_years',
            'skills', 'website', 'linkedin', 'twitter', 'language',
            'timezone', 'notifications_enabled'
        )


class UserDetailSerializer(serializers.ModelSerializer):
    """Serializer complet avec profil et compte"""
    
    profile = UserProfileSerializer(read_only=True)
    account = AccountUserSerializer(read_only=True)
    full_name = serializers.ReadOnlyField()
    user_type = serializers.ReadOnlyField(source='get_user_type')
    
    class Meta:
        model = customerUser
        fields = (
            'id', 'username', 'email', 'first_name', 'last_name',
            'full_name', 'phone', 'company', 'company_type',
            'address', 'avatar', 'bio', 'is_client', 'is_agency',
            'user_type', 'email_verified', 'phone_verified',
            'date_joined', 'created_at', 'updated_at',
            'profile', 'account'
        )
        read_only_fields = ('id', 'date_joined', 'created_at', 'updated_at')


class UserListSerializer(serializers.ModelSerializer):
    """Serializer pour la liste des utilisateurs (léger)"""
    
    full_name = serializers.ReadOnlyField()
    user_type = serializers.ReadOnlyField(source='get_user_type')
    account_status = serializers.CharField(source='account.status', read_only=True)
    
    class Meta:
        model = customerUser
        fields = (
            'id', 'username', 'email', 'full_name', 'company',
            'user_type', 'account_status', 'avatar', 'date_joined'
        )