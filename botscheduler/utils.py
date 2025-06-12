from django_celery_beat.models import PeriodicTask

def enable_task(task_name):
    """Enable a scheduled task"""
    PeriodicTask.objects.filter(task=task_name).update(enabled=True)

def disable_task(task_name):
    """Disable a scheduled task"""
    PeriodicTask.objects.filter(task=task_name).update(enabled=False)

def task_status(task_name):
    """Check if a task is enabled"""
    task = PeriodicTask.objects.filter(task=task_name).first()
    return task.enabled if task else False