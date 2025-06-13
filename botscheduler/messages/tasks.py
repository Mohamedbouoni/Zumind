# ===============================================================
#  Created by:   RIADVICE SUARL
#  Author:       Ghazi Triki
#  Contact:      devops@riadvice.tn
#  Copyright:    2025 RIADVICE SUARL (c)
#  All rights reserved. You may not use, distribute, or modify
#  this code in source or binary form without the express
#  written permission of RIADVICE SUARL.
# ===============================================================
from botscheduler import register_scheduled_task
from django.utils import timezone
from botserver.models.deletable_message import DeletableMessage

@register_scheduled_task(
    task_name="cleanup_expired_messages",
    schedule_minutes=1440,  # 24 hours
    description="Automatically deletes expired messages"
)
def cleanup_expired_messages(task=None):
    expired = DeletableMessage.objects.filter(expiry_date__lte=timezone.now())
    count = expired.count()
    expired.delete()
    return {"deleted": count, "timestamp": timezone.now().isoformat()}