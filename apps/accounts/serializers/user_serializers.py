from rest_framework import serializers
from ..models import CustomerUser, AccountUser, UserProfile


class CustomerUserSerializer(serializers.ModelSerializer):
    """Serializer de base pour CustomerUser"""
    
    full_name = serializers.ReadOnlyField()
    user_type = serializers.ReadOnlyField(source='get_user_type')
    
    class Meta:
        model = CustomerUser
        fields = (
            'id', 'username', 'email', 'first_name', 'last_name',
            'full_name', 'phone', 'company', 'company_type',
            'address', 'avatar', 'bio', 'is_client', 'is_agency',
            'user_type', 'email_verified', 'phone_verified',
            'date_joined', 'created_at', 'updated_at'
        )
        read_only_fields = ('id', 'date_joined', 'created_at', 'updated_at')


class CustomerUserUpdateSerializer(serializers.ModelSerializer):
    """Serializer pour mettre à jour les informations utilisateur"""
    
    class Meta:
        model = CustomerUser
        fields = (
            'first_name', 'last_name', 'phone', 'company',
            'company_type', 'address', 'avatar', 'bio'
        )
    
    def validate_phone(self, value):
        user = self.context['request'].user
        if value and CustomerUser.objects.filter(phone=value).exclude(id=user.id).exists():
            raise serializers.ValidationError("Ce numéro de téléphone est déjà utilisé.")
        return value


class AccountUserSerializer(serializers.ModelSerializer):
    """Serializer pour AccountUser"""
    
    user = CustomerUserSerializer(read_only=True)
    is_premium = serializers.ReadOnlyField()
    is_active_account = serializers.ReadOnlyField()
    
    class Meta:
        model = AccountUser
        fields = (
            'id', 'user', 'status', 'billing_address', 'tax_id',
            'subscription_type', 'max_projects', 'storage_limit',
            'api_calls_limit', 'account_created', 'last_login',
            'subscription_expires', 'two_factor_enabled',
            'is_premium', 'is_active_account'
        )
        read_only_fields = (
            'id', 'account_created', 'last_login', 'login_attempts',
            'last_password_change'
        )


class AccountUserUpdateSerializer(serializers.ModelSerializer):
    """Serializer pour mettre à jour AccountUser"""
    
    class Meta:
        model = AccountUser
        fields = (
            'billing_address', 'tax_id', 'subscription_type',
            'two_factor_enabled'
        )