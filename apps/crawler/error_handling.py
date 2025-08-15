# crawler/error_handling.py
from datetime import datetime, timedelta
from functools import wraps
import time
from venv import logger
from .exceptions import TokenExpiredError, RateLimitExceededError, PlatformAPIError

def retry_on_failure(max_retries=3, delay=1):
    """Decorator to retry function calls on failure"""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(max_retries):
                try:
                    return func(*args, **kwargs)
                except (RateLimitExceededError, TokenExpiredError) as e:
                    # Don't retry these specific errors
                    raise e
                except Exception as e:
                    if attempt == max_retries - 1:
                        raise e
                    time.sleep(delay * (2 ** attempt))  # Exponential backoff
            return None
        return wrapper
    return decorator

def handle_api_errors(response, platform):
    """Handle common API error responses"""
    if response.status_code == 401:
        raise TokenExpiredError(f"{platform} token has expired")
    elif response.status_code == 429:
        raise RateLimitExceededError(f"{platform} rate limit exceeded")
    elif response.status_code >= 400:
        raise PlatformAPIError(f"{platform} API error: {response.status_code} - {response.text}")

# Token refresh utility
class TokenManager:
    @staticmethod
    def refresh_token_if_needed(token_obj):
        """Check if token needs refresh and refresh if necessary"""
        from datetime import datetime, timedelta
        
        if token_obj.expires_at <= datetime.utcnow() + timedelta(minutes=5):
            # Token expires in 5 minutes or less, refresh it
            return TokenManager.refresh_access_token(token_obj)
        return token_obj
    
    @staticmethod
    def refresh_access_token(token_obj):
        """Refresh access token using refresh token"""
        import requests
        from django.conf import settings
        
        refresh_urls = {
            'twitter': 'https://api.twitter.com/2/oauth2/token',
            'instagram': 'https://graph.instagram.com/refresh_access_token',
            'facebook': 'https://graph.facebook.com/v18.0/oauth/access_token',
            'tiktok': 'https://open-api.tiktok.com/oauth/refresh_token/'
        }
        
        if token_obj.platform not in refresh_urls:
            raise PlatformAPIError(f"Token refresh not supported for {token_obj.platform}")
        
        try:
            refresh_token = token_obj.decrypt_token(token_obj.refresh_token)
            
            if token_obj.platform == 'twitter':
                data = {
                    'grant_type': 'refresh_token',
                    'refresh_token': refresh_token,
                    'client_id': settings.TWITTER_CLIENT_ID,
                }
                response = requests.post(refresh_urls['twitter'], data=data)
                
            elif token_obj.platform == 'instagram':
                params = {
                    'grant_type': 'ig_refresh_token',
                    'access_token': token_obj.decrypt_token(token_obj.access_token)
                }
                response = requests.get(refresh_urls['instagram'], params=params)
            
            # Handle response and update token
            if response.status_code == 200:
                token_data = response.json()
                token_obj.access_token = token_obj.encrypt_token(token_data['access_token'])
                if 'refresh_token' in token_data:
                    token_obj.refresh_token = token_obj.encrypt_token(token_data['refresh_token'])
                
                # Update expiry
                expires_in = token_data.get('expires_in', 3600)
                token_obj.expires_at = datetime.utcnow() + timedelta(seconds=expires_in)
                token_obj.save()
                
                return token_obj
            else:
                raise TokenExpiredError(f"Failed to refresh {token_obj.platform} token")
                
        except Exception as e:
            logger.error(f"Token refresh failed for {token_obj.platform}: {e}")
            raise TokenExpiredError(f"Token refresh failed: {e}")