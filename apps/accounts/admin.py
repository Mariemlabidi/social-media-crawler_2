from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models.customerUser import CustomerUser
from .models.accountUser import AccountUser
from .models.userProfile import UserProfile


@admin.register(CustomerUser)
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