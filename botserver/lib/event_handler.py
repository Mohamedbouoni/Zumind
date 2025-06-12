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
import logging
from botserver.lib.command_router import CommandRouter
from botserver.lib.zulip_client import ZulipBotClient
from botserver.lib.bot_ai import BotAI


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
            session_manager,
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
        self.session_manager = session_manager
        self.contexts = contexts
        self.bot_name = bot_name
        self.version = version
        self.permissions_set_context = permissions_set_context
        self.whitelist_set = whitelist_set
        self.command_router = command_router

        self.logger.info(
            "[ZulipEventHandler] Initialized with bot: %s, version: %s, contexts: %s, whitelist size: %d",
            bot_name,
            version,
            list(contexts.keys()) if isinstance(contexts, dict) else contexts,
            len(whitelist_set) if whitelist_set else 0
        )

    def is_user_whitelisted(self, email: str) -> bool:
        whitelisted = email in self.whitelist_set
        self.logger.debug("[ZulipEventHandler] is_user_whitelisted(%s): %s", email, whitelisted)
        return whitelisted

    def handle(self, event: dict):
        """
        Main entrypoint for event handling.
        Routes messages to commands or AI as appropriate.
        """
        self.logger.debug("[ZulipEventHandler] Received event: %s", event)

        if event.get("type") != "message":
            self.logger.debug("[ZulipEventHandler] Ignored non-message event: %s", event.get("type"))
            return

        msg = event.get("message")
        if not msg:
            self.logger.warning("[ZulipEventHandler] No message found in event.")
            return

        content = msg.get("content", "").strip()
        sender_email = msg.get("sender_email")
        self.logger.info("[ZulipEventHandler] Handling message from %s: %r", sender_email, content)

        # Ignore self or notification bot messages
        # TODO: put the ""notification-bot@zulip.com"" into a global variable or config vaiable
        if sender_email == self.zulip_client.client.email or sender_email == "notification-bot@zulip.com":
            self.logger.debug("[ZulipEventHandler] Ignoring message from self or notification bot.")
            return

        # Whitelist check
        if not self.is_user_whitelisted(sender_email):
            self.logger.warning("[ZulipEventHandler] Unauthorized sender: %s", sender_email)
            self.zulip_client.send_reply(
                "You are not authorized to use this bot. Please contact an administrator.", msg)
            return

        # Ignore unmentioned public messages
        if (
                msg.get("type") != "private"
                and not re.search(r"@\*\*{bot}\*\*".format(bot=self.bot_name), content)
                and not re.search(r"@{bot}".format(bot=self.bot_name), content)
        ):
            self.logger.debug("[ZulipEventHandler] Message not addressed to bot, ignoring.")
            return

        # Subcommand parsing and content cleanup
        subcommands = self.command_router.get_subcommands(content)
        self.logger.debug("[ZulipEventHandler] Extracted subcommands: %s", subcommands)

        content = re.sub(r"@\*\*{bot}\*\*".format(bot=self.bot_name), "", content)
        content = re.sub("@{bot}".format(bot=self.bot_name), "", content)
        content = content.strip()
        content = self.command_router.remove_subcommands(content, subcommands)
        self.logger.debug("[ZulipEventHandler] Cleaned message content: %r", content)

        # Dispatch admin/context/ai commands
        if subcommands and "help" in subcommands:
            self.logger.info("[ZulipEventHandler] !help command invoked.")
            self.command_router.print_help(msg, self.version)
            return
        if "contexts" in subcommands:
            self.logger.info("[ZulipEventHandler] !contexts command invoked.")
            help_message = "Available contexts:\n"
            for context_name, context_value in (
                    self.contexts if isinstance(self.contexts, list) else self.contexts.items()):
                help_message += f"- `!{context_name}`: {context_value}\n"
            self.zulip_client.send_reply(help_message, msg)
            return
        if "me" in subcommands:
            self.logger.info("[ZulipEventHandler] !me command invoked (not implemented).")
            self.zulip_client.send_reply("This functionality is not implemented yet.", msg)
            return
        if "set" in subcommands:
            self.logger.info("[ZulipEventHandler] !set command invoked.")
            self.command_router.process_set(self.zulip_client.client, msg, subcommands, content)
            return
        if "unset" in subcommands:
            self.logger.info("[ZulipEventHandler] !unset command invoked.")
            self.command_router.process_unset(self.zulip_client.client, msg, subcommands, content)
            return
        if "whitelist" in subcommands:
            self.logger.info("[ZulipEventHandler] !whitelist command invoked.")
            self.command_router.process_whitelist(self.zulip_client.client, msg, subcommands, content)
            return
        if "ai" in subcommands:
            self.logger.info("[ZulipEventHandler] !ai command invoked.")
            self.command_router.process_ai(self.zulip_client.client, msg, subcommands, content)
            return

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
        session_id = self.session_manager.get_session_id(msg)
        memory = self.bot_ai.get_message_history(session_id)
        self.logger.debug("[ZulipEventHandler] Session %s current memory: %s", session_id, memory.messages)

        try:
            # Use RAG if enabled or requested, else normal chat
            if getattr(self.bot_ai, "enable_rag", False) or ("rag" in subcommands):
                self.logger.info("[ZulipEventHandler] RAG mode invoked.")
                rag_result = self.bot_ai.rag_chain.invoke({"query": content})
                response = rag_result["result"]
                self.logger.debug("[ZulipEventHandler] RAG raw result: %r", rag_result)
            else:
                self.logger.info("[ZulipEventHandler] Passing to LangChain chatbot. Content: %r", content)
                result = self.bot_ai.chatbot.invoke({"input": content},
                                                    config={"configurable": {"session_id": session_id}})
                response = getattr(result, "content", result)
                self.logger.debug("[ZulipEventHandler] LangChain result raw object: %r", result)
                # Token usage self.logger
                if hasattr(result, "response_metadata") and "token_usage" in result.response_metadata:
                    usage = result.response_metadata["token_usage"]
                    prompt_tokens = usage.get("prompt_tokens", "?")
                    completion_tokens = usage.get("completion_tokens", "?")
                    total_tokens = usage.get("total_tokens", "?")
                    self.logger.info("[ZulipEventHandler] TOKENS: Prompt: %s, Completion: %s, Total: %s", prompt_tokens,
                                 completion_tokens, total_tokens)
                else:
                    self.logger.info("[ZulipEventHandler] No token usage information available.")
                # Remove any internal tags, e.g. </think>
                if isinstance(response, str) and "</think>" in response:
                    response = response.split("</think>", 1)[-1].strip()
        except Exception as e:
            self.logger.error("[ZulipEventHandler] AI error: %s", e, exc_info=True)
            response = "Sorry, there was a problem with the AI backend."

        # Finally, send reply
        self.logger.info("[ZulipEventHandler] Sending reply to %s", sender_email)
        self.zulip_client.send_reply(response, msg)
