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


class AIModelCommand(ZulipAICommand):
    command_name = "model"

    def handle(self, msg, subcommands, content, session_ai: SessionAI):
        bot_context: BotContext = injector().context()
        registry = injector().registry()

        scope = session_ai.get_session_id()
        provider_key = bot_context.get_context_config(ConfigKey.PROVIDER, scope=scope)

        provider_instance = registry.providers.get(provider_key)
        if not provider_instance:
            self.logger.error(f"Unknown provider: {provider_key}")
            self.send_reply(session_ai=session_ai,
                            response=_("⚠️ Unknown provider: ***{provider_key}***").format(provider_key=provider_key))
            return

        if not content:
            current_model = bot_context.get_context_config(ConfigKey.MODEL, scope=scope)
            self.logger.info(f"Showing current model for scope '{scope}': {current_model}")
            self.send_reply(session_ai=session_ai, response=_("Current model: ***{current_model}***").format(
                current_model=current_model or _('not set')))
            return

        model_name = content.strip()
        model_info = provider_instance.get_model_by_value(model_name)

        if not model_info:
            self.logger.warning(f"Invalid model: {model_name} (provider: {provider_key})")
            self.send_reply(session_ai=session_ai,
                            response=_("❌ Model not available: ***{model_name}***").format(model_name=model_name))
            return

        # Save config and confirm
        bot_context.set_context_config(ConfigKey.MODEL, raw_value=model_info["name"], scope=scope)
        self.logger.info(f"Model '{model_info['name']}' set for scope '{scope}' (provider: {provider_key})")

        self.send_reply(
            response=_(
                "✅ Model set to ***{model_name}*** for `{provider_key}`:\n"
                "> {model_description}"
            ).format(
                model_name=model_info['name'],
                provider_key=provider_key,
                model_description=model_info['description'] or ''
            ),
            session_ai=session_ai
        )
