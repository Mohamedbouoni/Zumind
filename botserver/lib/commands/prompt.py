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
from botserver.models.constants import ConfigKey


class AIPromptCommand(ZulipAICommand):
    command_name = "prompt"

    def handle(self, msg, subcommands, content, session_ai: SessionAI):
        self.logger.info("/ai prompt command invoked: %s", content)

        if not content:
            self.send_reply(session_ai=session_ai, response="❌ No content provided. Use `/ai prompt [your prompt]`")
            return

        # Setting the content as a context configuration
        key = ConfigKey.PROMPT.value
        context_scope = session_ai.get_session_id()

        session_ai.context.set_context_config(
            key=key,
            raw_value=content,
            scope=context_scope
        )

        self.send_reply(
            session_ai=session_ai,
            response=f"✅ Prompt set in session scope."
        )
