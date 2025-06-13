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


class Ruleset:
    @staticmethod
    def should_respond_to_message(msg, content):
        """Determine if the bot should respond to this message"""
        # Always respond to private messages
        if msg.get("type") == "private":
            return True

        # Check for @mentions (with or without a bold)
        is_mentioned = (
                re.search(r"@\*\*{bot}\*\*".format(bot=settings.BOT_NAME), content) or
                re.search(r"@{bot}".format(bot=settings.BOT_NAME), content)
        )

        # Check for /ai commands
        is_command = content.strip().startswith('/ai')

        return is_mentioned or is_command
