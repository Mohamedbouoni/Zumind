from django.db import models
from django.utils import timezone
from enum import Enum, unique

@unique
class MessageType(Enum):
    """Enum for different message types"""
    COMMAND = 'COMMAND' # A command executed by the user
    HELP = 'HELP' # Help reply shared by the AI bot
    ERROR = 'ERROR' # Error shared by the AI bot
    DEBUG = 'DEBUG' # A debug message by the bot

    @classmethod
    def choices(cls):
        return [(key.value, key.name) for key in cls]

class DeletableMessage(models.Model):
    """Message model with automatic expiry capability"""
    id = models.AutoField(primary_key=True)
    message_type = models.CharField(
        max_length=10,
        choices=MessageType.choices(),
        default=MessageType.COMMAND.value,
        help_text="Type of the message"
    )
    expiry_date = models.DateTimeField(
        help_text="Date when this message should be automatically deleted"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Deletable Message"
        verbose_name_plural = "Deletable Messages"
        indexes = [
            models.Index(fields=['expiry_date']),
            models.Index(fields=['message_type']),
        ]
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.message_type} message (expires: {self.expiry_date})"

    @property
    def is_expired(self):
        """Check if the message has expired"""
        return timezone.now() > self.expiry_date

    def save(self, *args, **kwargs):
        """Custom save logic"""
        if not self.expiry_date:
            # Default expiry: 7 days from creation
            self.expiry_date = timezone.now() + timezone.timedelta(minutes=5)
        super().save(*args, **kwargs)