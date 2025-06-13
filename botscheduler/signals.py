# ===============================================================
#  Created by:   RIADVICE SUARL
#  Author:       Ghazi Triki
#  Contact:      devops@riadvice.tn
#  Copyright:    2025 RIADVICE SUARL (c)
#  All rights reserved. You may not use, distribute, or modify
#  this code in source or binary form without the express
#  written permission of RIADVICE SUARL.
# ===============================================================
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