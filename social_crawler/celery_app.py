from celery import Celery
import os

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'social_crawler.settings')

app = Celery('social_crawler')
app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()
