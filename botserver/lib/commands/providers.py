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
from botserver.lib.session_ai import SessionAI


class AIProvidersCommand(ZulipAICommand):
    command_name = "providers"

    def handle(self, msg, subcommands, content, session_ai: SessionAI):
        providers_list = list(self.providers.keys())
        self.logger.info("Listing providers: %s", providers_list)
        self.send_reply(response="Available providers:\n- " + "\n- ".join(providers_list), session_ai=session_ai)
