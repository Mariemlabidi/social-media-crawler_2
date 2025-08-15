from rest_framework import permissions


class IsOwnerOrReadOnly(permissions.BasePermission):
    """
    Permission personnalisée pour permettre seulement au propriétaire
    d'un objet de le modifier.
    """
    
    def has_object_permission(self, request, view, obj):
        # Permissions de lecture pour toutes les requêtes,
        # mais écriture seulement pour le propriétaire de l'objet.
        if request.method in permissions.SAFE_METHODS:
            return True
        
        # Instance doit avoir un attribut `user`
        return obj.user == request.user


class IsOwner(permissions.BasePermission):
    """
    Permission personnalisée pour permettre seulement au propriétaire
    d'accéder à l'objet.
    """
    
    def has_object_permission(self, request, view, obj):
        # Instance doit avoir un attribut `user`
        return obj.user == request.user


class IsClientUser(permissions.BasePermission):
    """
    Permission pour les utilisateurs clients seulement.
    """
    
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.is_client


class IsAgencyUser(permissions.BasePermission):
    """
    Permission pour les utilisateurs agences seulement.
    """
    
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.is_agency


class IsActiveAccount(permissions.BasePermission):
    """
    Permission pour les comptes actifs seulement.
    """
    
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        
        # Vérifier si l'utilisateur a un compte actif
        if hasattr(request.user, 'account'):
            return request.user.account.is_active_account
        
        return False


class IsPremiumUser(permissions.BasePermission):
    """
    Permission pour les utilisateurs premium seulement.
    """
    
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        
        if hasattr(request.user, 'account'):
            return request.user.account.is_premium
        
        return False


# accounts/utils.py
from django.core.mail import send_mail
from django.conf import settings
from django.template.loader import render_to_string
from django.utils.html import strip_tags
import uuid
import os


def generate_username(first_name, last_name):
    """
    Génère un nom d'utilisateur unique basé sur le prénom et nom.
    """
    from .models import CustomUser
    
    base_username = f"{first_name.lower()}.{last_name.lower()}"
    username = base_username
    counter = 1
    
    while CustomUser.objects.filter(username=username).exists():
        username = f"{base_username}{counter}"
        counter += 1
    
    return username


def send_welcome_email(user):
    """
    Envoie un email de bienvenue à l'utilisateur.
    """
    subject = 'Bienvenue sur notre plateforme !'
    
    context = {
        'user': user,
        'site_name': settings.SITE_NAME if hasattr(settings, 'SITE_NAME') else 'Notre Site',
        'support_email': settings.SUPPORT_EMAIL if hasattr(settings, 'SUPPORT_EMAIL') else 'support@example.com',
    }
    
    html_message = render_to_string('accounts/emails/welcome_email.html', context)
    plain_message = strip_tags(html_message)
    
    try:
        send_mail(
            subject,
            plain_message,
            settings.EMAIL_HOST_USER,
            [user.email],
            html_message=html_message,
            fail_silently=False,
        )
        return True
    except Exception as e:
        print(f"Erreur envoi email: {e}")
        return False


def send_account_activation_email(user, activation_link):
    """
    Envoie un email d'activation de compte.
    """
    subject = 'Activez votre compte'
    
    context = {
        'user': user,
        'activation_link': activation_link,
        'site_name': settings.SITE_NAME if hasattr(settings, 'SITE_NAME') else 'Notre Site',
    }
    
    html_message = render_to_string('accounts/emails/activation_email.html', context)
    plain_message = strip_tags(html_message)
    
    try:
        send_mail(
            subject,
            plain_message,
            settings.EMAIL_HOST_USER,
            [user.email],
            html_message=html_message,
            fail_silently=False,
        )
        return True
    except Exception as e:
        print(f"Erreur envoi email d'activation: {e}")
        return False


def upload_avatar_path(instance, filename):
    """
    Génère un chemin unique pour l'upload d'avatar.
    """
    ext = filename.split('.')[-1]
    filename = f"{uuid.uuid4()}.{ext}"
    return os.path.join('avatars', str(instance.id), filename)


def validate_phone_number(phone):
    """
    Valide un numéro de téléphone (exemple simple).
    """
    import re
    
    # Supprimer tous les espaces et caractères spéciaux
    phone = re.sub(r'[^\d+]', '', phone)
    
    # Vérifier le format (exemple pour numéros tunisiens)
    patterns = [
        r'^\+216\d{8}$',  # +216 XXXXXXXX
        r'^216\d{8}$',    # 216 XXXXXXXX
        r'^\d{8}$',       # XXXXXXXX
    ]
    
    for pattern in patterns:
        if re.match(pattern, phone):
            return True
    
    return False


def get_user_ip(request):
    """
    Récupère l'IP de l'utilisateur.
    """
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip


def log_user_activity(user, action, ip_address=None, details=None):
    """
    Log l'activité utilisateur (à implémenter avec un modèle UserActivityLog si nécessaire).
    """
    # Cette fonction peut être étendue pour logger les activités
    # dans une base de données ou un fichier de log
    print(f"User {user.username} - {action} - IP: {ip_address} - Details: {details}")


# accounts/admin.py
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser, UserProfile, AccountUser


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    """Administration personnalisée pour CustomUser"""
    
    list_display = ('username', 'email', 'full_name', 'company', 'get_user_type', 
                    'is_active', 'date_joined')
    list_filter = ('is_active', 'is_client', 'is_agency', 'date_joined', 
                   'email_verified', 'phone_verified')
    search_fields = ('username', 'email', 'first_name', 'last_name', 'company')
    ordering = ('-date_joined',)
    
    fieldsets = UserAdmin.fieldsets + (
        ('Informations supplémentaires', {
            'fields': ('phone', 'company', 'company_type', 'address', 'avatar', 'bio')
        }),
        ('Type d\'utilisateur', {
            'fields': ('is_client', 'is_agency')
        }),
        ('Vérifications', {
            'fields': ('email_verified', 'phone_verified')
        }),
    )
    
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Informations supplémentaires', {
            'fields': ('email', 'first_name', 'last_name', 'phone', 'company', 
                      'is_client', 'is_agency')
        }),
    )


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    """Administration pour UserProfile"""
    
    list_display = ('user', 'job_title', 'experience_years', 'language', 'created_at')
    list_filter = ('gender', 'language', 'notifications_enabled', 'created_at')
    search_fields = ('user__username', 'user__email', 'job_title')
    raw_id_fields = ('user',)
    
    fieldsets = (
        ('Utilisateur', {
            'fields': ('user',)
        }),
        ('Informations personnelles', {
            'fields': ('date_of_birth', 'gender', 'job_title', 'experience_years', 'skills')
        }),
        ('Réseaux sociaux', {
            'fields': ('website', 'linkedin', 'twitter')
        }),
        ('Préférences', {
            'fields': ('language', 'timezone', 'notifications_enabled')
        }),
    )


@admin.register(AccountUser)
class AccountUserAdmin(admin.ModelAdmin):
    """Administration pour AccountUser"""
    
    list_display = ('user', 'status', 'subscription_type', 'is_premium', 
                    'account_created', 'last_login')
    list_filter = ('status', 'subscription_type', 'two_factor_enabled', 
                   'account_created')
    search_fields = ('user__username', 'user__email', 'tax_id')
    raw_id_fields = ('user',)
    
    fieldsets = (
        ('Utilisateur', {
            'fields': ('user',)
        }),
        ('Statut du compte', {
            'fields': ('status', 'subscription_type')
        }),
        ('Informations de facturation', {
            'fields': ('billing_address', 'tax_id')
        }),
        ('Limites et quotas', {
            'fields': ('max_projects', 'storage_limit', 'api_calls_limit')
        }),
        ('Sécurité', {
            'fields': ('two_factor_enabled', 'login_attempts', 'last_password_change')
        }),
        ('Dates', {
            'fields': ('last_login', 'subscription_expires')
        }),
    )
    
    readonly_fields = ('account_created', 'last_login', 'login_attempts')
    
    actions = ['activate_accounts', 'suspend_accounts']
    
    def activate_accounts(self, request, queryset):
        """Action pour activer les comptes sélectionnés"""
        count = 0
        for account in queryset:
            account.activate_account()
            count += 1
        
        self.message_user(request, f'{count} comptes activés avec succès.')
    activate_accounts.short_description = "Activer les comptes sélectionnés"
    
    def suspend_accounts(self, request, queryset):
        """Action pour suspendre les comptes sélectionnés"""
        count = 0
        for account in queryset:
            account.suspend_account()
            count += 1
        
        self.message_user(request, f'{count} comptes suspendus avec succès.')
    suspend_accounts.short_description = "Suspendre les comptes sélectionnés"