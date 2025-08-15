from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.utils import timezone
from datetime import timedelta

from ..models import UserProfile, CustomerUser
from ..serializers import (
    UserProfileSerializer,
    UserProfileUpdateSerializer,
    UserDetailSerializer
)


class ProfileDetailView(generics.RetrieveUpdateAPIView):
    """Vue pour voir et modifier le profil détaillé"""
    
    permission_classes = [IsAuthenticated]
    
    def get_serializer_class(self):
        if self.request.method == 'GET':
            return UserProfileSerializer
        return UserProfileUpdateSerializer
    
    def get_object(self):
        profile, created = UserProfile.objects.get_or_create(
            user=self.request.user
        )
        return profile


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def update_preferences(request):
    """Mettre à jour les préférences utilisateur"""
    user = request.user
    profile, created = UserProfile.objects.get_or_create(user=user)
    
    # Préférences autorisées
    allowed_prefs = [
        'language', 'timezone', 'notifications_enabled'
    ]
    
    updated_prefs = {}
    for pref in allowed_prefs:
        if pref in request.data:
            setattr(profile, pref, request.data[pref])
            updated_prefs[pref] = request.data[pref]
    
    profile.save()
    
    return Response({
        'message': 'Préférences mises à jour',
        'updated_preferences': updated_prefs
    }, status=status.HTTP_200_OK)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def update_social_links(request):
    """Mettre à jour les liens des réseaux sociaux"""
    user = request.user
    profile, created = UserProfile.objects.get_or_create(user=user)
    
    # Liens autorisés
    allowed_links = ['website', 'linkedin', 'twitter']
    
    updated_links = {}
    for link in allowed_links:
        if link in request.data:
            setattr(profile, link, request.data[link])
            updated_links[link] = request.data[link]
    
    profile.save()
    
    return Response({
        'message': 'Liens mis à jour',
        'updated_links': updated_links
    }, status=status.HTTP_200_OK)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def profile_completion(request):
    """Calculer le pourcentage de complétion du profil"""
    user = request.user
    profile = getattr(user, 'profile', None)
    
    # Champs à vérifier pour la complétion
    user_fields = ['first_name', 'last_name', 'phone', 'avatar', 'bio']
    profile_fields = ['date_of_birth', 'job_title', 'website'] if profile else []
    
    total_fields = len(user_fields) + len(profile_fields)
    completed_fields = 0
    
    # Vérifier les champs utilisateur
    for field in user_fields:
        if getattr(user, field, None):
            completed_fields += 1
    
    # Vérifier les champs profil
    if profile:
        for field in profile_fields:
            if getattr(profile, field, None):
                completed_fields += 1
    
    completion_percentage = (completed_fields / total_fields) * 100 if total_fields > 0 else 0
    
    return Response({
        'completion_percentage': round(completion_percentage, 2),
        'completed_fields': completed_fields,
        'total_fields': total_fields,
        'missing_fields': [
            field for field in user_fields 
            if not getattr(user, field, None)
        ] + ([
            field for field in profile_fields 
            if not getattr(profile, field, None)
        ] if profile else profile_fields)
    }, status=status.HTTP_200_OK)