# ===============================================================
#  Created by:   RIADVICE SUARL
#  Author:       Ghazi Triki
#  Contact:      devops@riadvice.tn
#  Copyright:    2025 RIADVICE SUARL (c)
#  All rights reserved. You may not use, distribute, or modify
#  this code in source or binary form without the express
#  written permission of RIADVICE SUARL.
# ===============================================================
import logging
from django.utils.translation import gettext as _
from django.conf import settings

from botserver.lib.commands.base import ZulipAICommand
from botserver.lib.ruleset import Ruleset
from botserver.lib.session_ai import SessionAI
from botserver.models.whitelist import Whitelist

logger = logging.getLogger(__name__)


class WhitelistCommand(ZulipAICommand):
    command_name = "whitelist"
    help = _("Manage whitelist for bot access")

    def handle(self, msg, subcommands, content, session_ai: SessionAI):
        if not Ruleset.is_sender_zulip_admin(session_ai.msg):
            reply = _("Only admins can manage the whitelist.")
            self.send_reply(session_ai=session_ai, response=reply)
            logger.warning("Non-admin user attempted to manage whitelist")
            return

        if not content:
            reply = _("Usage: @**bot** whitelist <add/remove> <user_id>")
            self.send_reply(session_ai=session_ai, response=reply)
            return

        values = content.split(" ")
        if len(values) < 2:
            reply = _("Missing user ID. Usage: @**bot** whitelist <add/remove> <user_id>")
            self.send_reply(session_ai=session_ai, response=reply)
            logger.warning(f"Missing user ID in command from user {session_ai.get_zulip_sender_id()}")
            return

        action = values[0]
        target_user_id = values[1]

        try:
            target_user_id = int(target_user_id)
        except (ValueError, TypeError):
            reply = _("Invalid user ID provided. Please use a valid numeric ID.")
            self.send_reply(session_ai=session_ai, response=reply)
            logger.error(f"Invalid user ID {target_user_id} provided by user {session_ai.get_zulip_sender_id()}")
            return

        admin_id = session_ai.get_zulip_sender_id()

        try:
            if action == "add":
                if Whitelist.objects.is_whitelisted(target_user_id):
                    reply = _("User already whitelisted.")
                    logger.info(f"Admin {admin_id} attempted to add already whitelisted user {target_user_id}")
                else:
                    Whitelist.objects.add_to_whitelist(target_user_id)
                    reply = _("User added to whitelist successfully.")
                    logger.info(f"Admin {admin_id} added user {target_user_id} to whitelist")
            elif action == "remove":
                if not Whitelist.objects.is_whitelisted(target_user_id):
                    reply = _("User not in whitelist.")
                    logger.info(f"Admin {admin_id} attempted to remove non-whitelisted user {target_user_id}")
                else:
                    Whitelist.objects.remove_from_whitelist(target_user_id)
                    reply = _("User removed from whitelist successfully.")
                    logger.info(f"Admin {admin_id} removed user {target_user_id} from whitelist")
            else:
                reply = _("Invalid action. Use 'add' or 'remove'.")
                logger.warning(f"Invalid action '{action}' used by admin {admin_id}")
        except Exception as e:
            reply = _("Error processing your request. Please try again.")
            logger.error(f"Error in whitelist command: {str(e)}")
            self.send_reply(session_ai=session_ai, response=reply)
            return

        self.send_reply(session_ai=session_ai, response=reply)
