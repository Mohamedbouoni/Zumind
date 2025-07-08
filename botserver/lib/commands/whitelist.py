# ===============================================================
#  Created by:   RIADVICE SUARL
#  Author:       Ghazi Triki
#  Contact:      devops@riadvice.tn
#  Copyright:    2025 RIADVICE SUARL (c)
#  All rights reserved. You may not use, distribute, or modify
#  this code in source or binary form without the express
#  written permission of RIADVICE SUARL.
# ===============================================================
from django.utils.translation import gettext as _
from botserver.lib.commands.base import ZulipAICommand
from django.utils.translation import gettext as _


class AIWhitelistCommand(ZulipAICommand):
    command_name = "whitelist"

    def handle(self, message, subcommands, content, session_ai=None):
        self.logger.info(f"/ai whitelist command invoked: {content}")

        # TODO: use localisation
        if not content:
            self.send_reply(message, response=_("❌ No user ID provided. Use `/ai whitelist <user_id>`"))
            return

        try:
            user_id = int(content.strip())
        except ValueError:
            self.send_reply(message, response="❌ Invalid user ID. Please provide a valid integer.")
            return

        # Validate the user ID by checking if the user exists in Zulip
        try:
            user_profile = UserProfile.objects.get(id=user_id)
        except UserProfile.DoesNotExist:
            self.send_reply(message, response=f"❌ User with ID `{user_id}` does not exist in Zulip.")
            return

        # Check if the user ID is already whitelisted
        if Whitelist.objects.filter(user_id=user_id).exists():
            self.send_reply(message, response=f"❌ User ID `{user_id}` is already whitelisted.")
            return

        # Add the user ID to the whitelist
        Whitelist.objects.create(user_id=user_id)

        self.send_reply(message, response=f"✅ User ID `{user_id}` has been whitelisted.")
