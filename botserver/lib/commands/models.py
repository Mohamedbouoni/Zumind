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


class AIModelsCommand(ZulipAICommand):
    command_name = "models"

    def handle(self, msg, subcommands, content):
        # FIXME
        container = injector()
        provider_key = container.command_router().db.get_user_setting("ai_provider") or "ovhcloud"
        provider = self.providers.get(provider_key)
        models_list = provider.list_models()
        self.send_reply(msg, f"Available models for {provider_key}:\n" + "\n".join(models_list))
        return
        # TODO old code to imepelemnt below
        models_list = provider_handler.list_models()
        # models_list is a list of strings, already numbered!
        self.zulip_client.send_reply(
            "Available models for provider **{}**:\n".format(provider_key) + "\n".join(models_list), msg
        )
