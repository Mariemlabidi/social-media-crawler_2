from datetime import datetime, timedelta
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework import status
import requests
from ..oauth.models import SocialMediaToken

from social_crawler import settings
from .services.twitter_oauth import Twitter_oauth


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def connect_twitter(request):
    """Handle Twitter OAuth callback"""
    code = request.data.get('code')
    
    # Exchange code for access token
    token_url = 'https://api.twitter.com/2/oauth2/token'
    data = {
        'code': code,
        'grant_type': 'authorization_code',
        'client_id': settings.TWITTER_CLIENT_ID,
        'client_secret': settings.TWITTER_CLIENT_SECRET,
        'redirect_uri': settings.TWITTER_REDIRECT_URI,
    }
    
    response = requests.post(token_url, data=data)
    token_data = response.json()
    
    # Store encrypted token
    social_token = SocialMediaToken(
        user_id=str(request.user.id),
        platform='twitter',
        access_token=SocialMediaToken().encrypt_token(token_data['access_token']),
        refresh_token=SocialMediaToken().encrypt_token(token_data.get('refresh_token', '')),
        expires_at=datetime.utcnow() + timedelta(seconds=token_data['expires_in'])
    )
    social_token.save()
    
    return Response({'status': 'connected'})


class TwitterAnalyticsView(APIView):
    def get(self, request):
        try:
            headers = {
                "Authorization": f"Bearer {settings.TWITTER_BEARER_TOKEN}"
            }

            # Récupérer ton user Twitter
            user_url = "https://api.twitter.com/2/users/by/username/TON_USERNAME"
            user_resp = requests.get(user_url, headers=headers).json()
            user_id = user_resp["data"]["id"]

            # Récupérer tes tweets récents avec stats
            tweets_url = f"https://api.twitter.com/2/users/{user_id}/tweets"
            params = {
                "max_results": 10,
                "tweet.fields": "public_metrics,created_at"
            }
            tweets_resp = requests.get(tweets_url, headers=headers, params=params).json()

            return Response({
                "user": user_resp,
                "tweets": tweets_resp
            }, status=status.HTTP_200_OK)

        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)
