from django.contrib.auth.models import AbstractUser, Group, Permission
from django.db import models
from datetime import datetime
import uuid

class CustomerUser(AbstractUser):
    """Utilisateur personnalisé utilisant le système d'auth Django"""
    
    # Champs personnalisés
    phone = models.CharField(max_length=20, blank=True, null=True)
    company = models.CharField(max_length=200, blank=True, null=True)
    company_type = models.CharField(max_length=100, blank=True, null=True)
    address = models.TextField(max_length=500, blank=True, null=True)
    created_at = models.DateTimeField(default=datetime.now)
    updated_at = models.DateTimeField(auto_now=True)
    
    # Types d'utilisateur
    is_client = models.BooleanField(default=True)
    is_agency = models.BooleanField(default=False)
    
    # Profil
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)
    bio = models.TextField(max_length=500, blank=True, null=True)
    
    # Vérification
    email_verified = models.BooleanField(default=False)
    phone_verified = models.BooleanField(default=False)

    groups = models.ManyToManyField(
        Group,
        related_name='customeruser_set',  # unique related_name
        blank=True,
        help_text='The groups this user belongs to.',
        verbose_name='groups'
    )
    user_permissions = models.ManyToManyField(
        Permission,
        related_name='customeruser_set',  # unique related_name
        blank=True,
        help_text='Specific permissions for this user.',
        verbose_name='user permissions'
    )
    
    class Meta:
        db_table = 'custom_user'
        verbose_name = 'Utilisateur'
        verbose_name_plural = 'Utilisateurs'
    
    def __str__(self):
        return f"{self.username} - {self.get_full_name()}"
    
    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}".strip()
    
    def get_user_type(self):
        if self.is_agency:
            return 'Agency'
        elif self.is_client:
            return 'Client'
        else:
            return 'User'