from celery import shared_task
import requests
from crawler.models import PostMetrics, SocialMediaToken

@shared_task
def crawl_twitter_data(user_id):
    """Crawl Twitter data for a specific user"""
    try:
        token_obj = SocialMediaToken.objects.get(user_id=user_id, platform='twitter')
        access_token = token_obj.decrypt_token(token_obj.access_token)
        
        headers = {'Authorization': f'Bearer {access_token}'}
        
        # Get user's tweets
        url = 'https://api.twitter.com/2/users/me/tweets'
        params = {
            'tweet.fields': 'created_at,public_metrics,author_id',
            'max_results': 100
        }
        
        response = requests.get(url, headers=headers, params=params)
        tweets = response.json().get('data', [])
        
        for tweet in tweets:
            metrics = PostMetrics(
                user_id=user_id,
                platform='twitter',
                post_id=tweet['id'],
                post_url=f"https://twitter.com/user/status/{tweet['id']}",
                content=tweet['text'][:200],
                created_at=tweet['created_at'],
                views=tweet['public_metrics'].get('impression_count', 0),
                likes=tweet['public_metrics'].get('like_count', 0),
                comments=tweet['public_metrics'].get('reply_count', 0),
                shares=tweet['public_metrics'].get('retweet_count', 0)
            )
            metrics.save()
            
    except Exception as e:
        print(f"Error crawling Twitter data: {e}")



@shared_task
def crawl_instagram_data(user_id):
    """Crawl Instagram data for a specific user"""
    try:
        token_obj = SocialMediaToken.objects.get(user_id=user_id, platform='instagram')
        access_token = token_obj.decrypt_token(token_obj.access_token)
        
        headers = {'Authorization': f'Bearer {access_token}'}
        url = 'https://graph.instagram.com/me/media'
        params = {
            'fields': 'id,caption,media_url,timestamp,like_count,comments_count',
            'limit': 100,
            'access_token': access_token
        }
        
        response = requests.get(url, params=params)
        posts = response.json().get('data', [])
        
        for post in posts:
            metrics = PostMetrics(
                user_id=user_id,
                platform='instagram',
                post_id=post['id'],
                post_url=post.get('media_url', ''),
                content=post.get('caption', '')[:200],
                created_at=post.get('timestamp', ''),
                views=0,  # Instagram API may not provide views
                likes=post.get('like_count', 0),
                comments=post.get('comments_count', 0),
                shares=0  # Not available
            )
            metrics.save()
    except Exception as e:
        print(f"Error crawling Instagram data: {e}")

@shared_task
def crawl_facebook_data(user_id):
    """Crawl Facebook data for a specific user"""
    try:
        token_obj = SocialMediaToken.objects.get(user_id=user_id, platform='facebook')
        access_token = token_obj.decrypt_token(token_obj.access_token)
        
        url = 'https://graph.facebook.com/v17.0/me/posts'
        params = {
            'fields': 'id,message,created_time,likes.summary(true),comments.summary(true),shares',
            'limit': 100,
            'access_token': access_token
        }
        
        response = requests.get(url, params=params)
        posts = response.json().get('data', [])
        
        for post in posts:
            likes = post.get('likes', {}).get('summary', {}).get('total_count', 0)
            comments = post.get('comments', {}).get('summary', {}).get('total_count', 0)
            shares = post.get('shares', {}).get('count', 0)
            metrics = PostMetrics(
                user_id=user_id,
                platform='facebook',
                post_id=post['id'],
                post_url=f"https://facebook.com/{post['id']}",
                content=post.get('message', '')[:200],
                created_at=post.get('created_time', ''),
                views=0,  # Facebook API may not provide views
                likes=likes,
                comments=comments,
                shares=shares
            )
            metrics.save()
    except Exception as e:
        print(f"Error crawling Facebook data: {e}")

@shared_task
def crawl_tiktok_data(user_id):
    """Crawl TikTok data for a specific user (stub)"""
    try:
        token_obj = SocialMediaToken.objects.get(user_id=user_id, platform='tiktok')
        access_token = token_obj.decrypt_token(token_obj.access_token)
        
        # TikTok API is not public; this is a placeholder
        # Replace with actual API calls if available
        print(f"Would crawl TikTok data for user {user_id} with token {access_token}")
    except Exception as e:
        print(f"Error crawling TikTok data: {e}")

        

@shared_task
def crawl_all_users_data():
    """Crawl data for all connected users"""
    users_with_tokens = SocialMediaToken.objects.distinct('user_id')
    
    for user_id in users_with_tokens:
        crawl_twitter_data.delay(user_id)
        crawl_instagram_data.delay(user_id)
        crawl_facebook_data.delay(user_id)
        crawl_tiktok_data.delay(user_id)

