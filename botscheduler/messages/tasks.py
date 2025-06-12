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