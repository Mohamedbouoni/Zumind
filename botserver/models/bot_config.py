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

from botserver.managers import BotConfigManager


class ConfigKey(models.TextChoices):
    PROVIDER = 'provider', 'PROVIDER'
    MODEL = 'model', 'MODEL'
    # Add more config keys as needed


class ConfigScope(models.TextChoices):
    """Enum for different config scopes"""
    APP = 'app', 'APP'
    USER = 'user', 'USER'
    TOPIC = 'topic', 'TOPIC'
    # Add more scopes as needed


class BotConfig(models.Model):
    """
    Stores bot configuration for a given scope.
    """
    key = models.CharField(
        max_length=100,
        choices=ConfigKey.choices
    )
    value = models.JSONField()
    scope = models.CharField(
        max_length=2048,
        choices=ConfigScope.choices,
        null=True, blank=True,
        help_text='Scope for this config: app, user, topic, etc.'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = BotConfigManager()

    def save(self, *args, **kwargs):
        # Auto-wrap the value if needed
        if not (isinstance(self.value, dict) and "value" in self.value):
            self.value = {"value": self.value}
        super().save(*args, **kwargs)

    class Meta:
        db_table = "botserver_bot_config"
        verbose_name = "Bot Configuration"
        verbose_name_plural = "Bot Configurations"
        unique_together = ('key', 'scope')
        indexes = [
            models.Index(fields=['key', 'scope']),
        ]

    def __str__(self):
        scope = self.scope or "global"
        return f"{self.key} [{scope}] = {self.value}"
