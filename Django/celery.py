import os
from celery import Celery
from datetime import timedelta
from celery.schedules import crontab

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Django.settings')

app = Celery('Django')

app.config_from_object('django.conf:settings', namespace='CELERY')

app.autodiscover_tasks()

app.conf.beat_schedule = {
    'get_manager_api_calling_every_15_seconds': {
        'task': 'transaction.tasks.test_task',
        'schedule': timedelta(seconds=15),
    },
    'mis_mail_automated_daily': {
        'task': 'transaction.tasks.test_task',
        'schedule': crontab(hour=12, minute=50),
    },
}