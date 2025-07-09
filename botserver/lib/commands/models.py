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
from botserver.containers import injector
from botserver.lib.commands.base import ZulipAICommand
from botserver.lib.context import BotContext
from botserver.lib.session_ai import SessionAI
from botserver.models.bot_config import ConfigKey


class AIModelsCommand(ZulipAICommand):
    command_name = "models"

    def handle(self, msg, subcommands, content, session_ai: SessionAI):
        bot_context: BotContext = injector().context()
        registry = injector().registry()
        scope = session_ai.get_session_id()

        provider_key = bot_context.get_context_config(ConfigKey.PROVIDER, scope=scope)
        provider = registry.providers.get(provider_key)

        if not provider:
            self.logger.error(f"Unknown provider: {provider_key}")
            self.send_reply(response=_("⚠️ Unknown provider: ***{provider_key}***").format(provider_key=provider_key),
                            session_ai=session_ai)
            return

        models = provider.list_models()
        if not models:
            self.logger.warning(f"No models available for provider: {provider_key}")
            self.send_reply(
                response=_("❌ No models available for ***{provider_key}***.").format(provider_key=provider_key),
                session_ai=session_ai)
            return

        self.send_reply(
            session_ai=session_ai,
            response=_("💡 Available models for `{provider_key}`:\n\n{models}").format(
                provider_key=provider_key,
                models="\n".join(models)
            )
        )
