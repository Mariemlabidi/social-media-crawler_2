from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.utils import timezone
from datetime import timedelta

from backend.apps.crawler.models import PostMetrics

class PostListView(generics.ListAPIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        user_id = str(request.user.id)
        platform = request.query_params.get('platform')
        days = int(request.query_params.get('days', 30))
        
        # Filter posts from last N days
        start_date = timezone.now() - timedelta(days=days)
        
        query = {'user_id': user_id, 'created_at__gte': start_date}
        if platform:
            query['platform'] = platform
            
        posts = PostMetrics.objects(**query).order_by('-created_at')
        
        # Serialize data
        posts_data = []
        for post in posts:
            posts_data.append({
                'id': str(post.id),
                'platform': post.platform,
                'post_id': post.post_id,
                'content': post.content,
                'created_at': post.created_at.isoformat(),
                'metrics': {
                    'views': post.views,
                    'likes': post.likes,
                    'comments': post.comments,
                    'shares': post.shares,
                    'engagement_rate': post.engagement_rate
                }
            })
        
        return Response({'posts': posts_data})

class AnalyticsOverviewView(generics.GenericAPIView):
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        user_id = str(request.user.id)
        days = int(request.query_params.get('days', 30))
        
        start_date = timezone.now() - timedelta(days=days)
        posts = PostMetrics.objects(user_id=user_id, created_at__gte=start_date)
        
        # Calculate aggregated metrics
        platforms_data = {}
        total_metrics = {'views': 0, 'likes': 0, 'comments': 0, 'shares': 0}
        
        for post in posts:
            platform = post.platform
            if platform not in platforms_data:
                platforms_data[platform] = {
                    'post_count': 0,
                    'total_views': 0,
                    'total_likes': 0,
                    'total_comments': 0,
                    'total_shares': 0,
                    'avg_engagement_rate': 0
                }
            
            platforms_data[platform]['post_count'] += 1
            platforms_data[platform]['total_views'] += post.views
            platforms_data[platform]['total_likes'] += post.likes
            platforms_data[platform]['total_comments'] += post.comments
            platforms_data[platform]['total_shares'] += post.shares
            
            # Add to totals
            total_metrics['views'] += post.views
            total_metrics['likes'] += post.likes
            total_metrics['comments'] += post.comments
            total_metrics['shares'] += post.shares
        
        # Calculate average engagement rates
        for platform_data in platforms_data.values():
            if platform_data['total_views'] > 0:
                total_engagement = (platform_data['total_likes'] + 
                                 platform_data['total_comments'] + 
                                 platform_data['total_shares'])
                platform_data['avg_engagement_rate'] = (total_engagement / platform_data['total_views']) * 100
        
        return Response({
            'total_metrics': total_metrics,
            'platforms': platforms_data,
            'period': f"{days} days"
        })