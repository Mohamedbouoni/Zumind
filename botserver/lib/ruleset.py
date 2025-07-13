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

from django.conf import settings
import logging

from django.db.models import QuerySet

from botserver.lib.session_ai import SessionAI
from botserver.models import AIUsageMetadata

logger = logging.getLogger(__name__)


class Ruleset:
    @staticmethod
    def should_respond_to_message(msg, content: str):
        """Determine if the bot should respond to this message"""
        # Always respond to private messages
        if msg.get("type") == "private" and len(msg.get('display_recipient')) == 2:
            return True

        # Check for @mentions (with or without a bold)
        is_mentioned = re.search(r"@\*\*{bot}\*\*".format(bot=settings.BOT_NAME.casefold()), content.casefold())

        # Check for /ai commands
        is_command = content.strip().startswith('/ai')

        return is_mentioned or is_command

    @staticmethod
    def is_sender_zulip_admin(msg):
        from botserver.containers import injector
        from botserver.lib.zulip_client import ZulipBotClient

        zulip_client: ZulipBotClient = injector().zulip_client()
        sender_id = msg.get("sender_id")
        logger.debug(f"Checking admin status for sender_id: {sender_id}")
        member = zulip_client.get_user_by_id(sender_id)
        is_admin = member.get("user", {}).get("is_admin")
        logger.debug(f"is_admin={is_admin}")
        return is_admin

    @staticmethod
    def get_tokens_sum(token_usage: QuerySet):
        grand_total = sum(item['total_tokens_sum'] for item in token_usage if item['total_tokens_sum'] is not None)
        return grand_total if token_usage else 0

    @staticmethod
    def can_consume_tokens(session_ai: SessionAI):
        from botserver.containers import injector
        from botserver.lib.config import BotConfig

        bot_config: BotConfig = injector().config()
        if bot_config.USER_MAX_TOKENS == 0:
            return True

        user_token_usage = Ruleset.get_tokens_sum(
            AIUsageMetadata.objects.get_user_token_usage(session_ai.get_zulip_sender_id()))

        logging.info(f'User {session_ai.get_zulip_sender_id()} consumed {user_token_usage} tokens')

        return user_token_usage < bot_config.USER_MAX_TOKENS
