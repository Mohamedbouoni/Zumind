from celery import shared_task
from django_celery_beat.models import PeriodicTask, IntervalSchedule


def register_scheduled_task(task_name, schedule_minutes, description=""):
    """Decorator to register and auto-schedule tasks"""

    def decorator(task_func):
        # Create Celery task
        celery_task = shared_task(name=task_name, bind=True)(task_func)

        # Auto-create schedule if not exists
        schedule, _ = IntervalSchedule.objects.get_or_create(
            every=schedule_minutes,
            period=IntervalSchedule.MINUTES,
            defaults={'period': 'minutes'}
        )

        PeriodicTask.objects.get_or_create(
            task=task_name,
            defaults={
                'name'       : f"Scheduled: {task_name}",
                'interval'   : schedule,
                'description': description,
                'enabled'    : True
            }
        )
        return celery_task

    return decorator