from django.db.models.signals import post_migrate
from django.dispatch import receiver
from django_celery_beat.models import IntervalSchedule


@receiver(post_migrate)
def create_default_intervals(sender, **kwargs):
    """Create common interval schedules after migration"""
    intervals = [
        (1, "1 minute"),
        (5, "5 minutes"),
        (15, "15 minutes"),
        (30, "30 minutes"),
        (60, "1 hour"),
        (1440, "1 day")
    ]

    for minutes, _ in intervals:
        IntervalSchedule.objects.get_or_create(
            every=minutes,
            period=IntervalSchedule.MINUTES
        )