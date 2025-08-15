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