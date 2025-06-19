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
    command_name = "unset"

    def handle(self, msg, subcommands, content):
        self.send_reply(msg, "Not implemented")
        return
        # TODO: integrate code below
        self.logger.info("/ai unset command invoked")
        self.command_router.process_unset(self.zulip_client.client, msg, subcommands, clean_content)
        return