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


class BotConfig(models.Model):
    """
    Stores bot configuration for a given context.
    - context: A string (or JSON) representing the scope: "global", user email, stream name, topic, etc.
    """
    key = models.CharField(max_length=100)
    value = models.JSONField()
    context = models.CharField(
        max_length=2048,
        null=True, blank=True,
        help_text='Scope for this config: "global", user email, stream name, etc.'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = BotConfigManager()

    class Meta:
        db_table= "botserver_bot_config"
        verbose_name = "Bot Configuration"
        verbose_name_plural = "Bot Configurations"
        unique_together = ('key', 'context')
        indexes = [
            models.Index(fields=['key', 'context']),
        ]

    def __str__(self):
        scope = self.context or "global"
        return f"{self.key} [{scope}] = {self.value}"
