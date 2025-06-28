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

from botserver.managers.ai_usage_metadata import AIUsageMetadataManager


class AIUsageMetadata(models.Model):
    # Required for linking to Zulip
    zulip_user_id = models.BigIntegerField()
    origin_zulip_message_id = models.BigIntegerField()
    response_zulip_message_id = models.BigIntegerField(null=True, blank=True)

    ai_provider = models.CharField(max_length=100)

    # From LangChain AIMessage.response_metadata
    model_name = models.CharField(max_length=200)
    finish_reason = models.CharField(max_length=100, null=True, blank=True)

    # Token usage
    prompt_tokens = models.IntegerField()
    completion_tokens = models.IntegerField()
    total_tokens = models.IntegerField()

    # LangChain run_id or job_id
    run_id = models.CharField(max_length=255, null=True, blank=True)

    # Timestamp
    timestamp = models.DateTimeField(auto_now_add=True)

    objects = AIUsageMetadataManager()

    class Meta:
        db_table = "botserver_ai_usage_metadata"
        verbose_name = "AI Usage Metadata"
        verbose_name_plural = "AI Usage Metadatas"
        indexes = [
            models.Index(fields=["zulip_user_id"]),
            models.Index(fields=["run_id"]),
            models.Index(fields=["timestamp"]),
        ]
        ordering = ["-timestamp"]

    def __str__(self):
        return f"AI usage [{self.model_name}] - {self.total_tokens} tokens at {self.timestamp}"
