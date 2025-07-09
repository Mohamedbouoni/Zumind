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


class AIProviderCommand(ZulipAICommand):
    command_name = "provider"

    def handle(self, msg, subcommands, provider_name, session_ai: SessionAI):
        bot_context: BotContext = injector().context()
        scope = session_ai.get_session_id()

        if not provider_name:
            # Show current provider
            current = bot_context.get_context_config(key=ConfigKey.PROVIDER, scope=scope)
            self.logger.info(f"Showing current provider for context '{scope}': {current}")
            self.send_reply(session_ai=session_ai,
                            response=_("Current provider for this chat context: ***{current}***").format(
                                current=current))
            return

        if provider_name not in self.providers:
            # Unknown provider
            self.logger.warning(f"Invalid provider requested: {provider_name}")
            self.send_reply(session_ai=session_ai,
                            response=_("❌ Unknown provider: ***{provider_name}***").format(provider_name=provider_name))
            return

        # Set new provider
        bot_context.set_context_config(key=ConfigKey.PROVIDER, raw_value=provider_name, scope=scope)
        self.logger.info(f"Provider '{provider_name}' set for context '{scope}'")
        self.send_reply(session_ai=session_ai,
                        response=_("✅ Provider set for this chat context: ***{provider_name}***").format(
                            provider_name=provider_name))
