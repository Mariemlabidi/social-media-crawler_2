from django.contrib.auth.models import AbstractUser
from django.db import models
from datetime import datetime
from .customerUser import CustomerUser

import uuid

class UserProfile(models.Model):
    """Profil étendu de l'utilisateur"""
    
    user = models.OneToOneField(CustomerUser, on_delete=models.CASCADE, related_name='profile')
    
    # Informations personnelles
    date_of_birth = models.DateField(blank=True, null=True)
    gender = models.CharField(
        max_length=10,
        choices=[
            ('M', 'Masculin'),
            ('F', 'Féminin'),
            ('O', 'Autre')
        ],
        blank=True,
        null=True
    )
    
    # Informations professionnelles
    job_title = models.CharField(max_length=100, blank=True, null=True)
    experience_years = models.PositiveIntegerField(blank=True, null=True)
    skills = models.TextField(blank=True, null=True)  # JSON field pour les compétences
    
    # Réseaux sociaux
    website = models.URLField(blank=True, null=True)
    linkedin = models.URLField(blank=True, null=True)
    twitter = models.URLField(blank=True, null=True)
    
    # Préférences
    language = models.CharField(max_length=10, default='fr')
    timezone = models.CharField(max_length=50, default='UTC')
    notifications_enabled = models.BooleanField(default=True)
    
    # Métadonnées
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'user_profile'
        verbose_name = 'Profil utilisateur'
        verbose_name_plural = 'Profils utilisateurs'
    
    def __str__(self):
        return f"Profil de {self.user.username}"