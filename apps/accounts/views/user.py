from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from datetime import timedelta            
from django.utils import timezone 

from ..models import CustomerUser, AccountUser
from ..serializers import (
    
    CustomerUserUpdateSerializer,
    AccountUserSerializer,
    AccountUserUpdateSerializer,
    UserDetailSerializer,
    UserListSerializer,
    UserLoginSerializer,
)


class UserProfileView(generics.RetrieveUpdateAPIView):
    """Vue pour voir et modifier le profil utilisateur"""
    
    permission_classes = [IsAuthenticated]
    
    def get_serializer_class(self):
        if self.request.method == 'GET':
            return UserDetailSerializer
        return CustomerUserUpdateSerializer
    
    def get_object(self):
        return self.request.user


class UserAccountView(generics.RetrieveUpdateAPIView):
    """Vue pour voir et modifier les informations du compte"""
    
    serializer_class = AccountUserSerializer
    permission_classes = [IsAuthenticated]
    
    def get_serializer_class(self):
        if self.request.method == 'GET':
            return AccountUserSerializer
        return AccountUserUpdateSerializer
    
    def get_object(self):
        account, created = AccountUser.objects.get_or_create(
            user=self.request.user
        )
        return account


class UserListView(generics.ListAPIView):
    """Vue pour lister les utilisateurs (admin seulement)"""
    
    queryset = CustomerUser.objects.all()
    serializer_class = UserListSerializer
    permission_classes = [IsAdminUser]
    
    def get_queryset(self):
        queryset = super().get_queryset()
        
        # Filtres
        user_type = self.request.query_params.get('user_type')
        status_filter = self.request.query_params.get('status')
        company = self.request.query_params.get('company')
        
        if user_type == 'client':
            queryset = queryset.filter(is_client=True)
        elif user_type == 'agency':
            queryset = queryset.filter(is_agency=True)
        
        if status_filter:
            queryset = queryset.filter(account__status=status_filter)
        
        if company:
            queryset = queryset.filter(company__icontains=company)
        
        return queryset.select_related('account')


class UserDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Vue pour voir, modifier ou supprimer un utilisateur (admin seulement)"""
    
    queryset = CustomerUser.objects.all()
    permission_classes = [IsAdminUser]
    
    def get_serializer_class(self):
        if self.request.method == 'GET':
            return UserDetailSerializer
        return CustomerUserUpdateSerializer


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def activate_account(request):
    """Activer son propre compte"""
    account, created = AccountUser.objects.get_or_create(user=request.user)
    account.activate_account()
    
    return Response({
        'message': 'Compte activé avec succès',
        'account': AccountUserSerializer(account).data
    }, status=status.HTTP_200_OK)


@api_view(['POST'])
@permission_classes([IsAdminUser])
def admin_activate_user(request, user_id):
    """Activer le compte d'un utilisateur (admin seulement)"""
    user = get_object_or_404(CustomerUser, id=user_id)
    account, created = AccountUser.objects.get_or_create(user=user)
    account.activate_account()
    
    return Response({
        'message': f'Compte de {user.username} activé avec succès',
        'account': AccountUserSerializer(account).data
    }, status=status.HTTP_200_OK)


@api_view(['POST'])
@permission_classes([IsAdminUser])
def admin_suspend_user(request, user_id):
    """Suspendre le compte d'un utilisateur (admin seulement)"""
    user = get_object_or_404(CustomerUser, id=user_id)
    account, created = AccountUser.objects.get_or_create(user=user)
    account.suspend_account()
    
    return Response({
        'message': f'Compte de {user.username} suspendu avec succès',
        'account': AccountUserSerializer(account).data
    }, status=status.HTTP_200_OK)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def user_stats(request):
    """Statistiques de l'utilisateur connecté"""
    user = request.user
    account = getattr(user, 'account', None)
    
    stats = {
        'user_info': {
            'username': user.username,
            'email': user.email,
            'full_name': user.full_name,
            'user_type': user.get_user_type(),
            'date_joined': user.date_joined,
        }
    }
    
    if account:
        stats['account_info'] = {
            'status': account.status,
            'subscription_type': account.subscription_type,
            'is_premium': account.is_premium,
            'account_created': account.account_created,
            'last_login': account.last_login,
            'max_projects': account.max_projects,
            'storage_limit': account.storage_limit,
            'api_calls_limit': account.api_calls_limit,
        }
    
    return Response(stats, status=status.HTTP_200_OK)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def deactivate_account(request):
    """Désactiver son propre compte"""
    user = request.user
    user.is_active = False
    user.save()
    
    # Mettre à jour le statut du compte
    if hasattr(user, 'account'):
        user.account.status = 'inactive'
        user.account.save()
    
    return Response({
        'message': 'Compte désactivé avec succès'
    }, status=status.HTTP_200_OK)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def upload_avatar(request):
    """Télécharger un avatar"""
    if 'avatar' not in request.FILES:
        return Response({
            'error': 'Aucun fichier fourni'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    user = request.user
    user.avatar = request.FILES['avatar']
    user.save()
    
    return Response({
        'message': 'Avatar mis à jour avec succès',
        'avatar_url': user.avatar.url if user.avatar else None
    }, status=status.HTTP_200_OK)


@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def remove_avatar(request):
    """Supprimer l'avatar"""
    user = request.user
    if user.avatar:
        user.avatar.delete()
        user.save()
    
    return Response({
        'message': 'Avatar supprimé avec succès'
    }, status=status.HTTP_200_OK)


@api_view(['GET'])
@permission_classes([IsAdminUser])
def admin_stats(request):
    """Statistiques générales pour les admins"""
    from django.db.models import Count, Q
    
    total_users = CustomerUser.objects.count()
    active_users = CustomerUser.objects.filter(is_active=True).count()
    client_users = CustomerUser.objects.filter(is_client=True).count()
    agency_users = CustomerUser.objects.filter(is_agency=True).count()
    
    # Statistiques des comptes
    account_stats = AccountUser.objects.aggregate(
        active_accounts=Count('id', filter=Q(status='active')),
        pending_accounts=Count('id', filter=Q(status='pending')),
        suspended_accounts=Count('id', filter=Q(status='suspended')),
        premium_accounts=Count('id', filter=Q(subscription_type__in=['premium', 'enterprise']))
    )
    
    stats = {
        'users': {
            'total': total_users,
            'active': active_users,
            'clients': client_users,
            'agencies': agency_users,
        },
        'accounts': account_stats,
        'recent_registrations': CustomerUser.objects.filter(
            date_joined__gte=timezone.now() - timedelta(days=30)
        ).count()
    }
    
    return Response(stats, status=status.HTTP_200_OK)