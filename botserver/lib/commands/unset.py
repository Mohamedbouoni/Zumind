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


class AISetCommand(ZulipAICommand):
    command_name = "unset"

    def handle(self, msg, subcommands, content, session_ai: SessionAI):
        self.send_reply(session_ai=session_ai, response="Not implemented")
        return
        # TODO: integrate code below
        self.logger.info("/ai unset command invoked")
        self.command_router.process_unset(self.zulip_client.client, msg, subcommands, clean_content)
        return
        self.logger.info("process_unset called by sender %s with content: %s", msg.get('sender_email'),
                         content)
        chunks = content.strip().split()
        if len(chunks) < 2:
            self.logger.warning("Not enough arguments to !unset command: %s", content)
            return
        context_name = chunks[1].lower()
        if self.permissions_set_context == "admin" and not self.zulip_client.msg_sent_by_admin(msg):
            self.logger.warning("Non-admin tried to unset context: %s", context_name)
            self.zulip_client.send_reply(response="Sorry, only admins can un/set contexts", session_ai=session_ai)
            return
        # self.db.delete_context(context_name)
        self.logger.info("Unset context: %s", context_name)
        self.zulip_client.send_reply(response=f"I have unset !{context_name}", session_ai=session_ai)
