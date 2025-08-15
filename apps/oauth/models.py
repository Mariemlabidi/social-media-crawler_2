
from django.conf import settings
from mongoengine import Document, StringField, DateTimeField
from cryptography.fernet import Fernet
import datetime

class SocialMediaToken(Document):
    user_id = StringField(required=True)
    platform = StringField(choices=['twitter', 'instagram', 'facebook', 'tiktok'])
    access_token = StringField() 
    refresh_token = StringField() 
    expires_at = DateTimeField()
    created_at = DateTimeField(default=datetime.datetime.utcnow)
    
    def encrypt_token(self, token):
        key = settings.ENCRYPTION_KEY
        f = Fernet(key)
        return f.encrypt(token.encode()).decode()
    
    def decrypt_token(self, encrypted_token):
        key = settings.ENCRYPTION_KEY
        f = Fernet(key)
        return f.decrypt(encrypted_token.encode()).decode()