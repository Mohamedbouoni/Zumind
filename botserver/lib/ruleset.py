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

logger = logging.getLogger(__name__)


class Ruleset:
    @staticmethod
    def should_respond_to_message(msg, content: str):
        """Determine if the bot should respond to this message"""
        # Always respond to private messages
        if msg.get("type") == "private" and len(msg.get('display_recipient')) == 2:
            return True

        # Check for /ai commands
        is_command = content.strip().startswith('/ai')
        if is_command:
            return True

        # Check for valid @mentions (plain mentions only, not bold formatted)
        is_mentioned = Ruleset._is_bot_mentioned(content)

        return is_mentioned

    @staticmethod
    def _is_bot_mentioned(content: str) -> bool:
        """
        cheking if the bot is mentioned in a way that should trigger a response
        returns True only for plain @BotName mentions (not bold formatted).
        Ignores mentions inside code blocks.
        """
        bot_name = settings.BOT_NAME

        # First, remove code blocks (both inline and multiline) from content
        content_without_code = Ruleset._remove_code_blocks(content)

        # Pattern for plain @BotName mentions (case insensitive)
        plain_mention_pattern = r'@{bot}'.format(bot=re.escape(bot_name))

        # Pattern for bold formatted mentions **@BotName**
        bold_mention_pattern = r'\*\*@{bot}\*\*'.format(bot=re.escape(bot_name))

        # Pattern for Zulip-style mentions @**BotName**
        zulip_mention_pattern = r'@\*\*{bot}\*\*'.format(bot=re.escape(bot_name))

        # Check if there are any plain mentions
        plain_mentions = re.findall(plain_mention_pattern, content_without_code, re.IGNORECASE)

        # Check if there are any bold mentions that should be ignored
        bold_mentions = re.findall(bold_mention_pattern, content_without_code, re.IGNORECASE)

        # Check if there are any Zulipstyle mention
        zulip_mentions = re.findall(zulip_mention_pattern, content_without_code, re.IGNORECASE)

        # Log for debugging
        logger.debug(f"Content without code blocks: '{content_without_code}'")
        logger.debug(f"Plain mentions found: {len(plain_mentions)}")
        logger.debug(f"Bold mentions found: {len(bold_mentions)}")
        logger.debug(f"Zulip mentions found: {len(zulip_mentions)}")

        # Only respond to plain mentions or Zulipstyle mentions
        # Do NOT respond to bold formatted mentions
        has_valid_mention = len(plain_mentions) > 0 or len(zulip_mentions) > 0
        has_invalid_mention = len(bold_mentions) > 0

        # If there are bold mentions, we need to check if they're the ONLY mentions
        # If there are both plain and bold mentions, we still respond (plain takes precedence)
        if has_invalid_mention and not has_valid_mention:
            logger.debug("Only bold formatted mentions found - ignoring")
            return False

        return has_valid_mention

    @staticmethod
    def _remove_code_blocks(content: str) -> str:
        """
        Remove code blocks from content to avoid triggering on mentions inside code.
        Handles both inline code (`code`) and multiline code blocks (```code```).
        """
        # Remove multiline code blocks first (```...```)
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
