# ===============================================================
#  Created by:   RIADVICE SUARL
#  Author:       Ghazi Triki
#  Contact:      devops@riadvice.tn
#  Copyright:    2025 RIADVICE SUARL (c)
#  All rights reserved. You may not use, distribute, or modify
#  this code in source or binary form without the express
#  written permission of RIADVICE SUARL.
# ===============================================================
import logging
import re

from django.conf import settings

from botserver.lib.bot_ai import BotAI
from botserver.lib.command_router import CommandRouter
from botserver.lib.ruleset import Ruleset
from botserver.lib.session_ai import SessionAI
from botserver.lib.zulip_client import ZulipBotClient


class ZulipEventHandler:
    """
    Handles all incoming Zulip events (messages) and dispatches them
    to the appropriate command or bot logic.
    """

    def __init__(
            self,
            zulip_client: ZulipBotClient,
            bot_ai: BotAI,
            db,
            contexts,
            bot_name,
            version,
            permissions_set_context,
            whitelist_set,
            command_router: CommandRouter,
    ):
        self.logger = logging.getLogger(__name__)
        self.zulip_client = zulip_client
        self.bot_ai = bot_ai
        self.db = db
        self.contexts = contexts
        self.bot_name = bot_name
        self.version = version
        self.permissions_set_context = permissions_set_context
        self.whitelist_set = whitelist_set
        self.command_router = command_router

        self.logger.info(
            "Initialized with bot: %s, version: %s, contexts: %s, whitelist size: %d",
            bot_name,
            version,
            list(contexts.keys()) if isinstance(contexts, dict) else contexts,
            len(whitelist_set) if whitelist_set else 0
        )

    def is_user_whitelisted(self, email: str) -> bool:
        whitelisted = email in self.whitelist_set
        self.logger.debug("is_user_whitelisted(%s): %s", email, whitelisted)
        return whitelisted

    def handle(self, event: dict):
        """
        Main entrypoint for event handling.
        Routes messages to commands or AI as appropriate.
        """
        if event.get("type") != "message":
            self.logger.debug("Ignored non-message event: %s", event.get("type"))
            return

        self.logger.debug("Received event: %s", event)

        msg = event.get("message")
        if not msg:
            self.logger.warning("No message found in event.")
            return

        content = msg.get("content", "").strip()
        sender_email = msg.get("sender_email")
        self.logger.info("Handling message from %s: %r", sender_email, content)

        # Ignore standard zulip commands
        if re.match(r'^(/me|/todo|/poll)', content):
            self.logger.debug("Ignoring zulip standard command message.")
            return

        # Ignore a self-sent message
        if sender_email == self.zulip_client.client.email:
            self.logger.debug("Ignoring self-sent message.")
            return

        # Ignore notification bot messages
        if sender_email == settings.ZULIP_NOTIFICATION_BOT_EMAIL:
            self.logger.debug("Ignoring message from notification bot.")
            return

        if not self.zulip_client.msg_sent_by_admin(msg):
            # Allowlist check
            if not self.is_user_whitelisted(sender_email):
                self.logger.warning("Unauthorized sender: %s", sender_email)
                self.zulip_client.send_reply(
                    "You are not authorized to use this bot. Please contact an administrator.", msg)
                return
        else:
            self.logger.debug("Admin user sending message: %s", msg['sender_id'])

        # Ignore unmentioned public messages
        if not Ruleset.should_respond_to_message(msg, content):
            self.logger.debug("Message not addressed to bot, ignoring.")
            return

        # Subcommand parsing and content cleanup
        command, subcommands, clean_content = self.command_router.get_subcommands(content)
        self.logger.debug("Extracted subcommands: %s", subcommands)

        # Dispatch commands (updated for Zulip /command syntax)
        if command == 'ai':
            # Handle /ai commands and legacy !ai
            if not subcommands or 'help' in subcommands:
                self.logger.info("/ai help command invoked")
                help_msg = f"""
                **AI Command Help (v{self.version})**
                `/ai help` - Show this help
                `/ai contexts` - List available contexts
                `/ai set <option=value>` - Configure settings
                `/ai ask <question>` - Query the AI
                """
                # FIXME OLD TO USE self.command_router.print_help(msg, self.version)
                self.zulip_client.send_reply(help_msg, msg)
                return

            if "contexts" in subcommands:
                self.logger.info("/ai contexts command invoked")
                help_message = "Available contexts:\n"
                for context_name, context_value in (
                        self.contexts if isinstance(self.contexts, list) else self.contexts.items()):
                    help_message += f"- `{context_name}`: {context_value}\n"  # Removed ! prefix
                self.zulip_client.send_reply(help_message, msg)
                return

            if "set" in subcommands:
                self.logger.info("/ai set command invoked")
                self.command_router.process_set(self.zulip_client.client, msg, subcommands, clean_content)
                return

            if "unset" in subcommands:
                self.logger.info("/ai unset command invoked")
                self.command_router.process_unset(self.zulip_client.client, msg, subcommands, clean_content)
                return

            if "whitelist" in subcommands:
                self.logger.info("/ai whitelist command invoked")
                self.command_router.process_whitelist(self.zulip_client.client, msg, subcommands, clean_content)
                return

            # Default AI processing if no subcommand matched
            self.logger.info("/ai command with no valid subcommand - processing as query")
            self.command_router.process_ai(self.zulip_client.client, msg, subcommands, clean_content)
            return

        # Legacy direct commands (now with / prefix)
        if subcommands and "help" in subcommands:
            self.logger.info("/help command invoked")
            self.command_router.print_help(msg, self.version)
            return

        if "contexts" in subcommands:
            self.logger.info("/contexts command invoked")
            help_message = "Available contexts:\n"
            for context_name, context_value in (
                    self.contexts if isinstance(self.contexts, list) else self.contexts.items()):
                help_message += f"- `{context_name}`: {context_value}\n"  # Removed ! prefix
            self.zulip_client.send_reply(help_message, msg)
            return

        if "me" in subcommands:
            self.logger.info("/me command invoked (not implemented)")
            self.zulip_client.send_reply("This functionality is not implemented yet.", msg)
            return

        # Clean mentions if needed (only when not using /ai syntax)
        if not command:
            content = re.sub(r"@\*\*{bot}\*\*".format(bot=self.bot_name), "", clean_content)
            content = re.sub("@{bot}".format(bot=self.bot_name), "", content).strip()

        self.logger.debug("Cleaned message content: %r", content)

        self.zulip_client.bot_typing(msg, True)
        # Context injection for conversation (add contexts as extra system messages if present)
        append_after_index = 1
        if isinstance(self.contexts, list):
            context_names = [context[0] for context in self.contexts]
            context_map = {context[0]: context[1] for context in self.contexts}
        elif isinstance(self.contexts, dict):
            context_names = list(self.contexts.keys())
            context_map = self.contexts
        else:
            context_names = []
            context_map = {}

        messages = [{"role": "system", "content": self.bot_ai.bot_prompt}, {"role": "user", "content": f"{content}"}]
        for context_name in context_names:
            if context_name in subcommands:
                context_value = context_map[context_name]
                messages.insert(append_after_index, {"role": "system", "content": f"{context_value}"})
                append_after_index += 1

        # Conversation/session memory & (optional) RAG handling
        session_id = SessionAI.get_session_id(msg)
        memory = self.bot_ai.get_message_history(session_id)
        self.logger.debug("Session %s current memory: %s", session_id, memory.messages)

        try:
            # Use RAG if enabled or requested, else normal chat
            if getattr(self.bot_ai, "enable_rag", False) or ("rag" in subcommands):
                self.logger.info("RAG mode invoked.")
                rag_result = self.bot_ai.rag_chain.invoke({"query": content})
                response = rag_result["result"]
                self.logger.debug("RAG raw result: %r", rag_result)
            else:
                self.logger.info("Passing to LangChain chatbot. Content: %r", content)
                result = self.bot_ai.chatbot.invoke({"input": content},
                                                    config={"configurable": {"session_id": session_id}})
                response = getattr(result, "content", result)
                self.logger.debug("LangChain result raw object: %r", result)
                # Token usage self.logger
                if hasattr(result, "response_metadata") and "token_usage" in result.response_metadata:
                    usage = result.response_metadata["token_usage"]
                    prompt_tokens = usage.get("prompt_tokens", "?")
                    completion_tokens = usage.get("completion_tokens", "?")
                    total_tokens = usage.get("total_tokens", "?")
                    self.logger.info("TOKENS: Prompt: %s, Completion: %s, Total: %s", prompt_tokens,
                                     completion_tokens, total_tokens)
                else:
                    self.logger.info("No token usage information available.")
                # Remove any internal tags, e.g. </think>
                if isinstance(response, str) and "</think>" in response:
                    response = response.split("</think>", 1)[-1].strip()
        except Exception as e:
            self.logger.error("AI error: %s", e, exc_info=True)
            response = "Sorry, there was a problem with the AI backend."

        # Finally, send a reply
        self.logger.info("Sending reply to %s", sender_email)
        self.zulip_client.bot_typing(msg, False)
        self.zulip_client.send_reply(response, msg)
