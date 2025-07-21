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
from langchain_core.messages import AIMessage

from botserver.lib.session_ai import SessionAI

from django.db.models import Sum


class AIUsageMetadataManager(models.Manager):
    def create_from_ai_message(
            self,
            ai_message: AIMessage,
            ai_session: SessionAI
    ):
        metadata = ai_message.response_metadata or {}

        token_usage = metadata.get("token_usage", {}) or {}
        # TODO: handle timestamp returned in the response
        return self.create(
            zulip_user_id=ai_session.get_zulip_sender_id(),
            origin_zulip_message_id=ai_session.get_zulip_message_id(),
            ai_provider=ai_session.get_ai_provider(),
            model_name=metadata.get("model_name"),
            finish_reason=metadata.get("finish_reason"),
            prompt_tokens=token_usage.get("prompt_tokens"),
            completion_tokens=token_usage.get("completion_tokens"),
            total_tokens=token_usage.get("total_tokens"),
            run_id=ai_message.id,
        )

    def set_response_message_id(self, origin_msg_id: int, response_msg_id: int):
        usage = self.get(origin_zulip_message_id=origin_msg_id)
        usage.response_zulip_message_id = response_msg_id
        usage.save(update_fields=["response_zulip_message_id"])
        return usage

    def get_user_token_usage(self, user_id):
        token_usage = self.filter(
            zulip_user_id=user_id
        ).values(
            'ai_provider',
            'model_name'
        ).annotate(
            total_tokens_sum=Sum('total_tokens')
        ).order_by('ai_provider', 'model_name')
        return token_usage
