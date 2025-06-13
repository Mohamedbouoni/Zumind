# ===============================================================
#  Created by:   RIADVICE SUARL
#  Author:       Ghazi Triki
#  Contact:      devops@riadvice.tn
#  Copyright:    2025 RIADVICE SUARL (c)
#  All rights reserved. You may not use, distribute, or modify
#  this code in source or binary form without the express
#  written permission of RIADVICE SUARL.
# ===============================================================
from django.db import models
from django.utils import timezone


class MessageType(models.TextChoices):
    """Enum for different message types"""
    COMMAND = 'command', 'COMMAND'  # A command executed by the user
    HELP = 'help', 'HELP'  # Help reply shared by the AI bot
    ERROR = 'error', 'ERROR'  # Error shared by the AI bot
    DEBUG = 'debug', 'DEBUG'  # A debug message by the bot


class DeletableMessage(models.Model):
    """Message model with automatic expiry capability"""
    message_id = models.IntegerField(
        unique=True,
        null=True,
        help_text="Unique message ID provided by Zulip"
    )
    message_type = models.CharField(
        max_length=10,
        choices=MessageType.choices,
        default=MessageType.COMMAND,
        help_text="Type of the message"
    )
    expiry_date = models.DateTimeField(
        help_text="Date when this message should be automatically deleted"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "botserver_deletable_message"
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
