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


class AIContextsCommand(ZulipAICommand):
    command_name = "contexts"

    def handle(self, msg, subcommands, content, session_ai: SessionAI):
        self.send_reply(session_a=session_ai, response="Not implemented")
        return
        # TODO: integrate code below
        self.logger.info("/ai contexts command invoked")
        help_message = "Available contexts:\n"
        for context_name, context_value in (
                self.contexts if isinstance(self.contexts, list) else self.contexts.items()):
            help_message += f"- `{context_name}`: {context_value}\n"  # Removed ! prefix
        self.zulip_client.send_reply(response=help_message, session_a=session_ai)
        return
        # TODO: old code below to reimplement
        self.logger.info("/contexts command invoked")
        help_message = "Available contexts:\n"
        for context_name, context_value in (
                self.contexts if isinstance(self.contexts, list) else self.contexts.items()):
            help_message += f"- `{context_name}`: {context_value}\n"  # Removed ! prefix
        self.zulip_client.send_reply(response=help_message, session_a=session_ai)
