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


class AISetCommand(ZulipAICommand):
    command_name = "model"

    def handle(self, msg, subcommands, content):
        self.send_reply(msg, "Not implemented")
        return
        # TODO: integrate code below
        if len(chunks) == 1:
            current_model = self.db.get_user_setting(f"{provider_key}_model")
            self.zulip_client.send_reply(f"Current model: **{current_model or 'not set'}**", msg)
        else:
            value = " ".join(chunks[1:]).strip()
            if provider_handler.is_model_valid(value):
                model_info = provider_handler.get_model_by_value(value)
                self.db.set_user_setting(f"{provider_key}_model", model_info["name"])
                self.ai.configure_model(model_info["name"])
                self.zulip_client.send_reply(
                    f"Model set to **{model_info['name']}** for {provider_key}:\n{model_info['description']}",
                    msg
                )
            else:
                self.zulip_client.send_reply(f"Model not available: {value}", msg)