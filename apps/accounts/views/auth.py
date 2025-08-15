from rest_framework import status, generics
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.authtoken.models import Token
from django.contrib.auth import login, logout
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import send_mail
from django.conf import settings
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from datetime import datetime

from ..models.customerUser import CustomerUser
from ..models.accountUser import AccountUser
from ..serializers import (
    UserRegistrationSerializer,
    UserLoginSerializer,
    ChangePasswordSerializer,
    PasswordResetSerializer,
    PasswordResetConfirmSerializer,
    CustomerUserSerializer,  
    CustomerUserUpdateSerializer,
    AccountUserSerializer,
    AccountUserUpdateSerializer
)


class RegisterView(generics.CreateAPIView):
    """Vue pour l'inscription des utilisateurs"""
    
    queryset = CustomerUser.objects.all()
    serializer_class = UserRegistrationSerializer
    permission_classes = [AllowAny]
    
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            token, created = Token.objects.get_or_create(user=user)
            
            return Response({
                'message': 'Utilisateur créé avec succès',
                'user': CustomerUserSerializer(user).data,
                'token': token.key
            }, status=status.HTTP_201_CREATED)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LoginView(generics.GenericAPIView):
    """Vue pour la connexion des utilisateurs"""
    
    serializer_class = UserLoginSerializer
    permission_classes = [AllowAny]
    
    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            user = serializer.validated_data['user']
            
            # Mettre à jour la dernière connexion
            if hasattr(user, 'account'):
                user.account.update_last_login()
            
            token, created = Token.objects.get_or_create(user=user)
            login(request, user)
            
            return Response({
                'message': 'Connexion réussie',
                'user': CustomerUserSerializer(user).data,
                'token': token.key
            }, status=status.HTTP_200_OK)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def logout_view(request):
    """Vue pour la déconnexion"""
    try:
        # Supprimer le token
        token = Token.objects.get(user=request.user)
        token.delete()
        logout(request)
        
        return Response({
            'message': 'Déconnexion réussie'
        }, status=status.HTTP_200_OK)
    except Token.DoesNotExist:
        return Response({
            'message': 'Déconnexion réussie'
        }, status=status.HTTP_200_OK)


class ChangePasswordView(generics.UpdateAPIView):
    """Vue pour changer le mot de passe"""
    
    serializer_class = ChangePasswordSerializer
    permission_classes = [IsAuthenticated]
    
    def get_object(self):
        return self.request.user
    
    def update(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            user = self.get_object()
            user.set_password(serializer.validated_data['new_password'])
            user.save()
            
            # Mettre à jour la date du dernier changement de mot de passe
            if hasattr(user, 'account'):
                user.account.last_password_change = datetime.now()
                user.account.save()
            
            return Response({
                'message': 'Mot de passe modifié avec succès'
            }, status=status.HTTP_200_OK)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class PasswordResetView(generics.GenericAPIView):
    """Vue pour demander la réinitialisation du mot de passe"""
    
    serializer_class = PasswordResetSerializer
    permission_classes = [AllowAny]
    
    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            email = serializer.validated_data['email']
            user = CustomerUser.objects.get(email=email)
            
            # Générer le token de réinitialisation
            token = default_token_generator.make_token(user)
            uid = urlsafe_base64_encode(force_bytes(user.pk))
            
            # Construire le lien de réinitialisation
            reset_link = f"{settings.FRONTEND_URL}/reset-password/{uid}/{token}/"
            
            # Envoyer l'email
            subject = 'Réinitialisation de votre mot de passe'
            message = f'''
            Bonjour {user.first_name or user.username},
            
            Vous avez demandé la réinitialisation de votre mot de passe.
            Cliquez sur le lien suivant pour créer un nouveau mot de passe :
            
            {reset_link}
            
            Ce lien expire dans 24 heures.
            Si vous n'avez pas demandé cette réinitialisation, ignorez cet email.
            
            Cordialement,
            L'équipe
            '''
            
            send_mail(
                subject,
                message,
                settings.EMAIL_HOST_USER,
                [email],
                fail_silently=False,
            )
            
            return Response({
                'message': 'Email de réinitialisation envoyé'
            }, status=status.HTTP_200_OK)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class PasswordResetConfirmView(generics.GenericAPIView):
    """Vue pour confirmer la réinitialisation du mot de passe"""
    
    serializer_class = PasswordResetConfirmSerializer
    permission_classes = [AllowAny]
    
    def post(self, request, uid, token, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            try:
                # Décoder l'UID
                user_id = urlsafe_base64_decode(uid).decode()
                user = CustomerUser.objects.get(pk=user_id)
                
                # Vérifier le token
                if default_token_generator.check_token(user, token):
                    user.set_password(serializer.validated_data['new_password'])
                    user.save()
                    
                    return Response({
                        'message': 'Mot de passe réinitialisé avec succès'
                    }, status=status.HTTP_200_OK)
                else:
                    return Response({
                        'error': 'Token invalide ou expiré'
                    }, status=status.HTTP_400_BAD_REQUEST)
                    
            except (TypeError, ValueError, CustomerUser.DoesNotExist):
                return Response({
                    'error': 'Lien de réinitialisation invalide'
                }, status=status.HTTP_400_BAD_REQUEST)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def verify_token(request):
    """Vérifier si le token est valide"""
    return Response({
        'valid': True,
         'user': CustomerUserSerializer(request.user).data
    }, status=status.HTTP_200_OK)