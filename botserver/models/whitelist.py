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

from botserver.managers.whitelist import WhitelistManager


class Whitelist(models.Model):
    user_id = models.PositiveIntegerField(unique=True)
    added_at = models.DateTimeField(auto_now_add=True)

    objects = WhitelistManager()

    class Meta:
        db_table = "botserver_whitelist"
        verbose_name = "Whitelisted zulip account"
        verbose_name_plural = "Whitelisted zulip accounts"
        ordering = ['-added_at']

    def __str__(self):
        return f"User ID: {self.user_id}"
