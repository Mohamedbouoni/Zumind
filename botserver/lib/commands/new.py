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
from botserver.lib.session_ai import SessionAI


class AIPromptCommand(ZulipAICommand):
    command_name = "new"

    def handle(self, msg, subcommands, content, session_ai: SessionAI):
        session_ai.bot_ai.clear_message_history(session_ai.get_session_id())

        reply = _("Your chat history has been cleared. You can now start a new conversation.")

        self.send_reply(session_ai=session_ai, response=reply)
