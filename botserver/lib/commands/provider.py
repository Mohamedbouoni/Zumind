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


class AIProviderCommand(ZulipAICommand):
    command_name = "provider"

    def handle(self, msg, subcommands, content):
        if not subcommands:
            current = self.db.get_user_setting("ai_provider") or "ovhcloud"
            self.send_reply(msg, f"Current provider: **{current}**")
        else:
            self._handle_set_provider(msg, subcommands[0])

    def _handle_set_provider(self, msg, provider_name):
        if provider_name in self.providers:
            self.db.set_user_setting("ai_provider", provider_name)
            self.bot.configure_provider(provider_name)
            self.send_reply(msg, f"Provider set to **{provider_name}**")
        else:
            self.send_reply(msg, f"Unknown provider: {provider_name}")
        return
        # TODO: implement back code below
        provider_key, chunks = "", ""
        if len(chunks) == 1:
            self.logger.info("Showing current provider: %s", provider_key)
            self.zulip_client.send_reply(f"Current provider: **{provider_key}**", msg)
        else:
            new_provider = chunks[1].lower()
            if new_provider in self.providers:
                self.db.set_user_setting("ai_provider", new_provider)
                self.ai.configure_provider(new_provider)
                self.logger.info("Changed provider to %s", new_provider)
                self.zulip_client.send_reply(f"Provider set to **{new_provider}**", msg)
            else:
                self.logger.warning("Unknown provider: %s", new_provider)
                self.zulip_client.send_reply(f"Unknown provider: {new_provider}", msg)