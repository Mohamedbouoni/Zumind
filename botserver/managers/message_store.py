# ===============================================================
#  Created by:   RIADVICE SUARL
#  Author:       Ghazi Triki
#  Contact:      devops@riadvice.tn
#  Copyright:    2025 RIADVICE SUARL (c)
#  All rights reserved. You may not use, distribute, or modify
#  this code in source or binary form without the express
#  written permission of RIADVICE SUARL.
# ===============================================================
import re

from django.db import models


class MessageStoreManager(models.Manager):
    def for_session(self, session_id):
        """All messages for a session."""
        return self.get_queryset().filter(session_id=session_id)

    def total_token_usage(self, session_id):
        """
        Calculates the sum of tokens used for all messages in a session:
        - For 'ai' messages: uses response_metadata['token_usage']['total_tokens'] if present,
          otherwise tries usage_metadata['total_tokens'], otherwise counts words.
        - For 'human' messages: counts words in content.
        Returns dict: {'total_tokens': N, 'ai_tokens': M, 'human_tokens': K}
        """
        qs = self.for_session(session_id)
        ai_tokens = 0
        human_tokens = 0
        for msg in qs:
            m = msg.message or {}
            typ = m.get("type")
            data = m.get("data", {})
            content = data.get("content", "")
            if typ == "ai":
                # Prefer response_metadata.token_usage.total_tokens
                resp_meta = data.get("response_metadata", {})
                usage_meta = data.get("usage_metadata", {})
                token_usage = resp_meta.get("token_usage") or usage_meta
                tks = (token_usage or {}).get("total_tokens")
                if isinstance(tks, int):
                    ai_tokens += tks
                else:
                    # Fallback to word count
                    ai_tokens += len(re.findall(r"\S+", content))
            elif typ == "human":
                # Just count words
                human_tokens += len(re.findall(r"\S+", content))
        return {
            "total_tokens": ai_tokens + human_tokens,
            "ai_tokens": ai_tokens,
            "human_tokens": human_tokens
        }

    def filter_by_message_type(self, session_id, msg_type="ai"):
        """Filter messages by JSON 'type'."""
        return self.for_session(session_id).filter(message__type=msg_type)
