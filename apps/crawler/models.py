from mongoengine import Document, StringField, IntField, DateTimeField, FloatField
import datetime

class PostMetrics(Document):
    user_id = StringField(required=True, max_length=100)
    platform = StringField(choices=['twitter', 'instagram', 'facebook', 'tiktok'])
    post_id = StringField(required=True, max_length=200)
    post_url = StringField(max_length=500)
    content = StringField(max_length=500)  # Truncated content
    
    # Timestamps
    created_at = DateTimeField()  # When post was created
    crawled_at = DateTimeField(default=datetime.datetime.utcnow)  # When we crawled it
    
    # Metrics
    views = IntField(default=0)
    likes = IntField(default=0)
    comments = IntField(default=0)
    shares = IntField(default=0)
    engagement_rate = FloatField(default=0.0)
    
    # Metadata
    meta = {
        'indexes': [
            ('user_id', 'platform'),
            ('created_at',),
            'post_id'
        ]
    }
    
    def calculate_engagement_rate(self):
        if self.views > 0:
            total_engagement = self.likes + self.comments + self.shares
            self.engagement_rate = (total_engagement / self.views) * 100
        return self.engagement_rate

class UserProfile(Document):
    user_id = StringField(required=True, unique=True)
    email = StringField(max_length=200)
    connected_platforms = IntField(StringField(max_length=50))
    created_at = DateTimeField(default=datetime.datetime.utcnow)
    last_crawl = DateTimeField()
    
    # Platform-specific user IDs
    twitter_user_id = StringField()
    instagram_user_id = StringField()
    facebook_user_id = StringField()
    tiktok_user_id = StringField()