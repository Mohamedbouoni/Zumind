# ===============================================================
#  Created by:   RIADVICE SUARL
#  Author:       Ghazi Triki
#  Contact:      devops@riadvice.tn
#  Copyright:    2025 RIADVICE SUARL (c)
#  All rights reserved. You may not use, distribute, or modify
#  this code in source or binary form without the express
#  written permission of RIADVICE SUARL.
# ===============================================================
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