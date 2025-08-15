from django.urls import path
from .views import TwitterAnalyticsView

urlpatterns = [
    path("twitter/analytics/", TwitterAnalyticsView.as_view(), name="twitter-analytics"),
]
