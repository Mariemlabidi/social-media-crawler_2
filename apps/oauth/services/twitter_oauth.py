# apps/oauth/services/twitter_service.py
import os
import requests
from django.conf import settings

class Twitter_oauth:
    BASE_URL = "https://api.twitter.com/2"

    def __init__(self):
        self.bearer_token = os.getenv("TWITTER_BEARER_TOKEN", None)
        if not self.bearer_token:
            raise ValueError("⚠️ Twitter Bearer Token not found in environment")

    def _headers(self):
        return {"Authorization": f"Bearer {self.bearer_token}"}

    def get_user(self, username="TwitterDev"):
        url = f"{self.BASE_URL}/users/by/username/{username}"
        resp = requests.get(url, headers=self._headers())
        resp.raise_for_status()
        return resp.json()

    def get_user_tweets(self, user_id, max_results=10):
        url = f"{self.BASE_URL}/users/{user_id}/tweets"
        params = {"max_results": max_results, "tweet.fields": "public_metrics,created_at"}
        resp = requests.get(url, headers=self._headers(), params=params)
        resp.raise_for_status()
        return resp.json()
