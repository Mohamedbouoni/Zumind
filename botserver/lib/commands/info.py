# ===============================================================
#  Created by:   RIADVICE SUARL
#  Author:       Ghazi Triki
#  Contact:      devops@riadvice.tn
#  Copyright:    2025 RIADVICE SUARL (c)
#  All rights reserved. You may not use, distribute, or modify
#  this code in source or binary form without the express
#  written permission of RIADVICE SUARL.
# ===============================================================
from botserver.lib.commands.base import ZulipAICommand
from botserver.lib.session_ai import SessionAI


class AIPromptCommand(ZulipAICommand):
    command_name = "info"

    def handle(self, msg, subcommands, content, session_ai: SessionAI):
        provider = session_ai.get_ai_provider()
        model = session_ai.get_ai_model()
        max_tokens = session_ai.get_ai_max_tokens()
        temperature = session_ai.get_ai_temperature()

        reply = (
            f":info: **Zumind AI Session Details**\n"
            f"- Provider: `{provider}`\n"
            f"- Model: `{model}`\n"
            f"- Max Tokens: `{max_tokens}`\n"
            f"- Temperature: `{temperature}`"
        )

        self.send_reply(session_ai=session_ai, response=reply)
