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
    command_name = "set"

    def handle(self, msg, subcommands, content, session_ai: SessionAI):
        self.send_reply(msg, "Not implemented")
        return
        # TODO: integrate code below
        self.logger.info("/ai set command invoked")
        self.command_router.process_set(self.zulip_client.client, msg, subcommands, clean_content)
        return
        self.logger.info("process_set called by sender %s with content: %s", msg.get('sender_email'),
                         content)
        chunks = content.strip().split()
        if len(chunks) < 3:
            self.logger.warning("Not enough arguments to !set command: %s", content)
            return
        context_name = chunks[1].lower()
        disabled = ["topic", "stream", "new", "help", "contexts", "set", "unset", "me", "admin", "stats"]
        if context_name in disabled:
            self.logger.warning("Attempt to set a disabled context: %s", context_name)
            self.zulip_client.send_reply(f"Sorry, you can't set context for {context_name}", msg)
            return
        if self.permissions_set_context == "admin" and not self.zulip_client.msg_sent_by_admin(msg):
            self.logger.warning("Non-admin tried to set context: %s", context_name)
            self.zulip_client.send_reply("Sorry, only admins can un/set contexts", msg)
            return
        context_value = " ".join(chunks[2:])
        # FIXME : renable self.db.upsert_context(context_name, context_value)
        self.logger.info("Set context: %s = %s", context_name, context_value)
        self.zulip_client.send_reply(f"I have set !{context_name} to: {context_value}", msg)