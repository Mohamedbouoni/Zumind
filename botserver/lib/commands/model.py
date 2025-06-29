# ===============================================================
#  Created by:   RIADVICE SUARL
#  Author:       Ghazi Triki
#  Contact:      devops@riadvice.tn
#  Copyright:    2025 RIADVICE SUARL (c)
#  All rights reserved. You may not use, distribute, or modify
#  this code in source or binary form without the express
#  written permission of RIADVICE SUARL.
# ===============================================================
from botserver.containers import injector
from botserver.lib.commands.base import ZulipAICommand
from botserver.lib.context import BotContext
from botserver.lib.session_ai import SessionAI
from botserver.models.bot_config import ConfigKey


class AIModelCommand(ZulipAICommand):
    command_name = "model"

    def handle(self, msg, subcommands, content, session_ai: SessionAI):
        bot_context: BotContext = injector().context()
        registry = injector().registry()

        scope = session_ai.get_session_id()
        provider_key = bot_context.get_context_config(ConfigKey.PROVIDER, scope=scope)

        provider_instance = registry.providers.get(provider_key)
        if not provider_instance:
            self.logger.error("Unknown provider: %s", provider_key)
            self.send_reply(session_ai=session_ai, response=f":warning: Unknown provider: ***{provider_key}***")
            return

        if not content:
            current_model = bot_context.get_context_config(ConfigKey.MODEL, scope=scope)
            self.logger.info("Showing current model for scope '%s': %s", scope, current_model)
            self.send_reply(session_ai=session_ai, response=f"Current model: ***{current_model or 'not set'}***")
            return

        model_name = content.strip()
        model_info = provider_instance.get_model_by_value(model_name)

        if not model_info:
            self.logger.warning("Invalid model: %s (provider: %s)", model_name, provider_key)
            self.send_reply(session_ai=session_ai, response=f":cross_mark: Model not available: ***{model_name}***")
            return

        # Save config and confirm
        bot_context.set_context_config(ConfigKey.MODEL, raw_value=model_info["name"], scope=scope)
        self.logger.info("Model '%s' set for scope '%s' (provider: %s)", model_info["name"], scope, provider_key)

        self.send_reply(
            response=
            f":check: Model set to ***{model_info['name']}*** for `{provider_key}`:\n"
            f"> {model_info['description']}",
            session_ai=session_ai
        )
