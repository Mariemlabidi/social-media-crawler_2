from django.contrib.auth.models import AbstractUser
from django.db import models
from datetime import datetime
import uuid
from .customerUser import CustomerUser
from .userProfile import UserProfile


class AccountUser(models.Model):
    """Modèle pour la gestion des comptes utilisateurs avec des informations supplémentaires"""
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(CustomerUser, on_delete=models.CASCADE, related_name='account')
    
    # Statut du compte
    ACCOUNT_STATUS_CHOICES = [
        ('active', 'Actif'),
        ('inactive', 'Inactif'),
        ('suspended', 'Suspendu'),
        ('pending', 'En attente'),
    ]
    status = models.CharField(max_length=20, choices=ACCOUNT_STATUS_CHOICES, default='pending')
    
    # Informations de facturation
    billing_address = models.TextField(blank=True, null=True)
    tax_id = models.CharField(max_length=50, blank=True, null=True)
    
    # Paramètres du compte
    subscription_type = models.CharField(
        max_length=20,
        choices=[
            ('free', 'Gratuit'),
            ('premium', 'Premium'),
            ('enterprise', 'Entreprise'),
        ],
        default='free'
    )
    
    # Limites et quotas
    max_projects = models.PositiveIntegerField(default=5)
    storage_limit = models.PositiveIntegerField(default=1000)  # en MB
    api_calls_limit = models.PositiveIntegerField(default=1000)
    
    # Dates importantes
    account_created = models.DateTimeField(auto_now_add=True)
    last_login = models.DateTimeField(blank=True, null=True)
    subscription_expires = models.DateTimeField(blank=True, null=True)
    
    # Sécurité
    two_factor_enabled = models.BooleanField(default=False)
    login_attempts = models.PositiveIntegerField(default=0)
    last_password_change = models.DateTimeField(blank=True, null=True)
    
    class Meta:
        db_table = 'account_user'
        verbose_name = 'Compte utilisateur'
        verbose_name_plural = 'Comptes utilisateurs'
    
    def __str__(self):
        return f"Compte de {self.user.username}"
    
    @property
    def is_premium(self):
        return self.subscription_type in ['premium', 'enterprise']
    
    @property
    def is_active_account(self):
        return self.status == 'active'
    
    def activate_account(self):
        """Active le compte utilisateur"""
        self.status = 'active'
        self.save()
    
    def suspend_account(self):
        """Suspend le compte utilisateur"""
        self.status = 'suspended'
        self.save()
    
    def update_last_login(self):
        """Met à jour la date de dernière connexion"""
        self.last_login = datetime.now()
        self.save(update_fields=['last_login'])


# Signal pour créer automatiquement le profil et le compte
from django.db.models.signals import post_save
from django.dispatch import receiver

@receiver(post_save, sender=CustomerUser)
def create_user_profile_and_account(sender, instance, created, **kwargs):
    """Crée automatiquement un profil et un compte pour chaque nouvel utilisateur"""
    if created:
        UserProfile.objects.create(user=instance)
        AccountUser.objects.create(user=instance)