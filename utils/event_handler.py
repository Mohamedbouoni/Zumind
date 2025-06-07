import logging
import re
from typing import Any, Dict

from utils.command_router import CommandRouter
from utils.zulip_client import ZulipBotClient
from utils.bot_ai import BotAI
from utils.command_router import CommandRouter

class ZulipEventHandler:
    def __init__(self, zulip_client: ZulipBotClient, bot_ai: BotAI, db, session_manager, contexts, bot_name, version, permissions_set_context, whitelist_set, command_router : CommandRouter):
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

    def is_user_whitelisted(self, email):
        return email in self.whitelist_set

    def handle(self, event):
        if event["type"] != "message":
            return
        msg = event["message"]
        content = msg["content"].strip()

        if msg["sender_email"] == self.zulip_client.client.email or msg["sender_email"] == "notification-bot@zulip.com":
            return

        if not self.is_user_whitelisted(msg["sender_email"]):
            self.zulip_client.send_reply(
                "You are not authorized to use this bot. Please contact an administrator.", msg)
            return

        if (
            msg["type"] != "private"
            and not re.search(r"@\*\*{bot}\*\*".format(bot=self.bot_name), content)
            and not re.search(r"@{bot}".format(bot=self.bot_name), content)
        ):
            return

        subcommands = self.command_router.get_subcommands(content)
        content = re.sub(r"@\*\*{bot}\*\*".format(bot=self.bot_name), "", content)
        content = re.sub("@{bot}".format(bot=self.bot_name), "", content)
        content = content.strip()
        content = self.command_router.remove_subcommands(content, subcommands)

        # Dispatch commands
        if subcommands and "help" in subcommands:
            self.command_router.print_help(msg, self.version)
            return
        if "contexts" in subcommands:
            help_message = "Available contexts:\n"
            for context_name, context_value in self.contexts:
                help_message += f"- `!{context_name}`: {context_value}\n"
            self.zulip_client.send_reply(help_message, msg)
            return
        if "me" in subcommands:
            self.zulip_client.send_reply("This functionality is not implemented yet.", msg)
            return
        if "set" in subcommands:
            self.command_router.process_set(self.zulip_client.client, msg, subcommands, content)
            return
        if "unset" in subcommands:
            self.command_router.process_unset(self.zulip_client.client, msg, subcommands, content)
            return
        if "whitelist" in subcommands:
            self.command_router.process_whitelist(self.zulip_client.client, msg, subcommands, content)
            return

        # --- Context injection (contexts are handled as extra system messages) ---
        append_after_index = 1
        context_names = [context[0] for context in self.contexts]
        context_map = {context[0]: context[1] for context in self.contexts}
        messages = [{"role": "system", "content": self.bot_ai.prompt}, {"role": "user", "content": f"{content}"}]
        for context_name in context_names:
            if context_name in subcommands:
                context_value = context_map[context_name]
                messages.insert(append_after_index, {"role": "system", "content": f"{context_value}"})
                append_after_index += 1

        # --- Conversation/Session Memory & RAG Handling ---
        session_id = self.session_manager.get_session_id(msg)
        memory = self.bot_ai.get_message_history(session_id)
        logging.debug(f"Session {session_id} current memory: {memory.messages}")

        try:
            if self.bot_ai.enable_rag or ("rag" in subcommands):
                logging.debug(f"RAG query: {content}")
                rag_result = self.bot_ai.enable_rag.invoke({"query": content})
                response = rag_result["result"]
                logging.debug(f"RAG raw result: {rag_result!r}")
            else:
                logging.debug(f"LangChain input (content): {content!r}")
                result = self.bot_ai.chatbot.invoke({"input": content}, config={"configurable": {"session_id": session_id}})
                response = result.content
                logging.debug(f"LangChain result raw object: {result!r}")

                # Token usage logging
                if hasattr(result, "response_metadata") and "token_usage" in result.response_metadata:
                    usage = result.response_metadata["token_usage"]
                    prompt_tokens = usage.get("prompt_tokens", "?")
                    completion_tokens = usage.get("completion_tokens", "?")
                    total_tokens = usage.get("total_tokens", "?")
                    logging.info(f"TOKENS: Prompt: {prompt_tokens}, Completion: {completion_tokens}, Total: {total_tokens}")
                else:
                    logging.info("No token usage information available.")

                if "</think>" in response:
                    response = response.split("</think>", 1)[-1].strip()
        except Exception as e:
            logging.error(f"AI error: {e}", exc_info=True)
            response = "Sorry, there was a problem with the AI backend."

        self.zulip_client.send_reply(response, msg)
