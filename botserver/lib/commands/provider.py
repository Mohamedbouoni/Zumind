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


class AIProviderCommand(ZulipAICommand):
    command_name = "provider"

    def handle(self, msg, subcommands, provider_name):
        bot_context: BotContext = injector().context()
        scope = SessionAI.get_session_id(msg)
        if provider_name in self.providers:
            bot_context.set_context_config(key=ConfigKey.PROVIDER, raw_value=provider_name,
                                           scope=scope)
            # self.bot.configure_provider(provider_name)
            self.send_reply(msg, f"Provider set to for this chat context: ***{provider_name}***")
        elif not provider_name:
            provider_name= bot_context.get_context_config(key=ConfigKey.PROVIDER, scope=scope)
            self.logger.info("Showing current provider for this chat context: %s", provider_name)
            self.zulip_client.send_reply(f"Current provider for this chat context: ***{provider_name}***", msg)
        else:
            self.send_reply(msg, f"Unknown provider: ***{provider_name}***")
