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
from botserver.containers import injector
from botserver.lib.session_ai import SessionAI


class AIHelpCommand(ZulipAICommand):
    command_name = "help"

    def handle(self, msg, subcommands, content, session_ai: SessionAI):
        container = injector()
        self.logger.info("/ai help command invoked")
        help_msg = _("""
        **AI Command Help (v{version})**
        `/ai help` - Show this help
        `/ai contexts` - List available contexts
        `/ai set <option=value>` - Configure settings
        `/ai ask <question>` - Query the AI
        """).format(version=container.config().VERSION)
        # FIXME OLD TO USE self.command_router.print_help(msg, self.version)
        self.zulip_client.send_reply(reply=help_msg, session_a=session_ai)
        return
        # TODO: integrate legacy version into help page

        self.logger.info(f"Sending help message (version: {version})")
        help_message = _("""# AI Assistant

        This is a chatbot assistant supporting multiple AI providers (OpenAI, OVHcloud Mistral, etc.).
        It uses your selected model to generate replies.
    
        ## How to use

        Mention the bot, e.g. `@**{bot_name}** hello!`, or send a private message.

        ## Subcommands
    
        **General**
        - `!help` — Show this help message
    
        **AI provider/model management**
        - `!ai providers` — List all available AI providers
        - `!ai provider` — Show current provider
        - `!ai provider <provider>` — Set provider (e.g. `openai`, `ovhcloud`)
        - `!ai models` — List models for the current provider
        - `!ai model` — Show current model
        - `!ai model <model name>` — Set current model for provider
    
        **Context management**
        - `!contexts` — List all available contexts and their values
        - `!set context <name> <value>` — Upsert a context (e.g. `!set context cicada Cicada is a business wallet`)
        - `!unset context <name>` — Delete a context
    
        **Other**
        - `!new` — Start a new conversation (clear previous context)
        - `!me` — Show your user settings (if implemented)
        - `!whitelist add/remove <email>` — (Admin) Add or remove an email from the whitelist
    
        ---
    
        **Examples:**
        - `@{bot_name} !ai provider openai !ai model gpt-4o What's the weather today?`
        - `@{bot_name} !contexts`
        - `@{bot_name} !set context cicada Cicada is a business wallet`
        - `@{bot_name} !new Hello!`              Bot version: {version}                 """).format(
            bot_name=self.bot_name, version=version)
        message_id = self.zulip_client.send_reply(response=help_message, session_ai=session_ai)
        deletable_message = DeletableMessage(message_id=message_id, message_type=MessageType.HELP)
        deletable_message.save()
