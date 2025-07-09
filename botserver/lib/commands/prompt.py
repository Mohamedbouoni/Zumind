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
from botserver.models.constants import ConfigKey


class AIPromptCommand(ZulipAICommand):
    command_name = "prompt"

    def handle(self, msg, subcommands, content, session_ai: SessionAI):
        self.logger.info(f"/ai prompt command invoked: {content}", )

        if not content:
            self.send_reply(session_ai=session_ai,
                            response=_(
                                "❌ No content provided. Use `/ai prompt [your prompt]`, `/ai prompt show`, or `/ai prompt clear`."))
            return

        if content.lower() == "show":
            self.show_prompt(session_ai)
        elif content.lower() == "clear":
            self.clear_prompt(session_ai)
        else:
            self.set_prompt(content, session_ai)

    def set_prompt(self, content, session_ai: SessionAI):
        key = ConfigKey.PROMPT.value
        context_scope = session_ai.get_session_id()

        session_ai.context.set_context_config(
            key=key,
            raw_value=content,
            scope=context_scope
        )

        self.send_reply(
            session_ai=session_ai,
            response=_("✅ Prompt set in session scope.")
        )

    def show_prompt(self, session_ai: SessionAI):
        key = ConfigKey.PROMPT.value
        context_scope = session_ai.get_session_id()
        prompt = session_ai.context.get_context_config(key, scope=context_scope)

        if prompt:
            self.send_reply(
                session_ai=session_ai,
                response=_("Current prompt in session scope:\n\n{prompt}").format(prompt=prompt)
            )
        else:
            self.send_reply(
                session_ai=session_ai,
                response=_("❌ No prompt set in session scope.")
            )

    def clear_prompt(self, session_ai: SessionAI):
        key = ConfigKey.PROMPT.value
        context_scope = session_ai.get_session_id()

        session_ai.context.set_context_config(
            key=key,
            raw_value=None,
            scope=context_scope
        )

        self.send_reply(
            session_ai=session_ai,
            response=_("✅ Prompt cleared in session scope.")
        )
