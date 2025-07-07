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
from botserver.lib.commands.base import ZulipAICommand
from botserver.lib.session_ai import SessionAI


class AISetCommand(ZulipAICommand):
    command_name = "whitelist"

    def handle(self, msg, subcommands, content, session_ai: SessionAI):
        self.send_reply(session_ai=session_ai, response=_("Not implemented"))
        return
        # TODO: integrate code below
        self.logger.info("/ai whitelist command invoked")
        self.command_router.process_whitelist(self.zulip_client.client, msg, subcommands, clean_content)
        return
        ## TODO : implement below
        self.logger.info(f"process_whitelist called by sender {msg.get('sender_email')} with content: {content}")
        chunks = content.strip().split()
        if len(chunks) < 3:
            self.logger.warning(f"Not enough arguments for whitelist command: {content}")
            self.zulip_client.send_reply(
                response="Invalid whitelist command. Use '!whitelist add <email>' or '!whitelist remove <email>'",
                session_ai=session_ai)
            return
        action, email = chunks[1], chunks[2]
        if action == "add" and self.zulip_client.msg_sent_by_admin(msg):
            self.whitelist_set.add(email)
            self.logger.info(f"Added {email} to whitelist")
            self.zulip_client.send_reply(response=f"Added {email} to the whitelist.", session_ai=session_ai)
        elif action == "remove" and self.zulip_client.msg_sent_by_admin(msg):
            self.whitelist_set.remove(email)
            self.logger.info(f"Removed {email} from whitelist")
            self.zulip_client.send_reply(response=f"Removed {email} from the whitelist.", session_ai=session_ai)
        else:
            self.logger.warning(f"Invalid whitelist action or insufficient permissions: {content}")
            self.zulip_client.send_reply(response="Invalid command or insufficient permissions.", session_ai=session_ai)
