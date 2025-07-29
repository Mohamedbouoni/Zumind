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
        # Always respond to private messages (both 1-on-1 and group private messages)
        if msg.get("type") == "private":
            return True

        # Check for valid @mentions (plain mentions only, not bold formatted)
        is_mentioned = Ruleset._is_bot_mentioned(content)

        return is_mentioned

    @staticmethod
    def _is_bot_mentioned(content: str) -> bool:
        """
        Check if the bot is mentioned in a way that should trigger a response.
        Returns True only for:
        - Plain @BotName mentions (case-insensitive)
        - Zulip-style @**BotName** mentions
        Ignores:
        - Bold formatted **@BotName** mentions
        - Mentions inside code blocks
        """
        bot_name = settings.BOT_NAME
        if not bot_name or not content:
            return False

        # Remove code blocks first
        content_without_code = Ruleset._remove_code_blocks(content)

        # Combined pattern for both mention types
        mention_pattern = re.compile(
            r'(?:'  # Start non-capturing group for alternatives
            r'(?<!\*\*)@{0}(?!\*\*)'  # Plain mention (not surrounded by **)
            r'|'  # OR
            r'@\*\*{0}\*\*'  # Zulip-style mention
            r')'.format(re.escape(bot_name)),
            re.IGNORECASE
        )

        # Search for any valid mention
        has_valid_mention = bool(mention_pattern.search(content_without_code))

        logger.debug(
            f"Bot mention check - Content: '{content_without_code}', "
            f"Result: {has_valid_mention}"
        )

        return has_valid_mention

    @staticmethod
    def _remove_code_blocks(content: str) -> str:
        """
        Remove code blocks from content to avoid triggering on mentions inside code.
        Handles both inline code (`code`) and multiline code blocks (```code```).
        """
        # Remove multiline code blocks first (```...```)Rv
        content = re.sub(r'```.*?```', '', content, flags=re.DOTALL)

        # Remove inline code blocks (`...`)
        content = re.sub(r'`[^`]*`', '', content)

        return content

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
