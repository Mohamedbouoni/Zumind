# ===============================================================
#  Created by:   RIADVICE SUARL
#  Author:       Ghazi Triki
#  Contact:      devops@riadvice.tn
#  Copyright:    2025 RIADVICE SUARL (c)
#  All rights reserved. You may not use, distribute, or modify
#  this code in source or binary form without the express
#  written permission of RIADVICE SUARL.
# ===============================================================
import logging
import uuid

from django.db import models

logger = logging.getLogger(__name__)


class ContextScope(models.TextChoices):
    """Enum for different message types"""
    APP = 'app', 'APP'
    USER = 'user', 'USER'
    TOPIC = 'topic', 'TOPIC'


class Context(models.Model):
    """Stores bot contexts/sessions"""
    uuid = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    scope = models.CharField(
        max_length=10,
        choices=ContextScope.choices,
        default=ContextScope.USER,
        help_text="Context type"
    )
    name = models.CharField(max_length=255, primary_key=True)
    value = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Bot Context"
        verbose_name_plural = "Bot Contexts"
        ordering = ['-updated_at']

    def __str__(self):
        return f"{self.name} (updated: {self.updated_at})"
