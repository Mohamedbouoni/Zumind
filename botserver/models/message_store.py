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

from botserver.managers import MessageStoreManager


class MessageStore(models.Model):
    """
    ORM for the 'message_store' table used by Langchain.
    - session_id: user, conversation, or other context ID.
    - message: JSON with structure depending on 'type' (human or ai).
    """
    id = models.AutoField(primary_key=True)
    session_id = models.TextField(null=True, blank=True)
    message = models.JSONField(null=True, blank=True)

    objects = MessageStoreManager()

    class Meta:
        db_table = "message_store"
        managed = False

    def __str__(self):
        msg_type = (self.message or {}).get("type", "unknown")
        return f"Msg {self.id} [{msg_type}] - {self.session_id}"
