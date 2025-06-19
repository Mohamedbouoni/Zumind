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


class AIProvidersCommand(ZulipAICommand):
    command_name = "providers"

    def handle(self, msg, subcommands, content):
        providers_list = list(self.providers.keys())
        self.send_reply(msg, "Available providers:\n- " + "\n- ".join(providers_list))
        return
        # TODO: integrate code below
        # providers_list = list(self.providers.keys())
        #    self.logger.info("Listing providers: %s", providers_list)
        #    self.zulip_client.send_reply("Available providers:\n- " + "\n- ".join(providers_list), msg)