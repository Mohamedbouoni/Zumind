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
from importlib import import_module
from pathlib import Path

from botserver.lib.bot_ai import BotAI
from botserver.lib.commands.base import ZulipAICommand
from botserver.lib.db import BotDB
from botserver.lib.providers.openai import OpenAIProvider
from botserver.lib.providers.ovhcloud import OVHCloudProvider
from botserver.lib.zulip_client import ZulipBotClient


class CommandRouter:
    """
    Routes and executes commands sent to the Zulip bot.
    Handles admin, context, whitelist, and AI provider/model selection logic.
    """

    def __init__(self, zulip_client: ZulipBotClient, bot_name: str, permissions_set_context, contexts, whitelist_set,
                 ai: BotAI):
        self.logger = logging.getLogger(__name__)
        self.db = BotDB()
        self.zulip_client = zulip_client
        self.bot_name = bot_name
        self.permissions_set_context = permissions_set_context
        self.contexts = contexts
        self.whitelist_set = whitelist_set
        self.ai = ai
        self.commands = self._discover_commands()

        # Register your AI providers here
        self.providers = {
            "ovhcloud": OVHCloudProvider(self.db),
            "openai"  : OpenAIProvider(self.db)
        }
        self.logger.info("Initialized with providers: %s", list(self.providers.keys()))

    def _discover_commands(self) -> dict:
        """Dynamically load all commands"""
        commands = {}
        commands_dir = Path(__file__).parent / "commands"

        for file in commands_dir.glob("*.py"):
            if file.stem == "base":
                continue

            module = import_module(f"botserver.lib.commands.{file.stem}")
            for name, obj in vars(module).items():
                if (
                        isinstance(obj, type)
                        and issubclass(obj, ZulipAICommand)
                        and obj != ZulipAICommand
                ):
                    commands[obj.command_name] = obj(self.ai, self.zulip_client)

        return commands

    # ----- Utility Methods -----

    def get_subcommands(self, content):
        """
        Enhanced Zulip command parser with /ai handling
        Returns: (main_command, subcommands, cleaned_content)
        """
        content = content.strip()

        # Case 1: Standalone /ai command (show help)
        if content.lower() == '/ai':
            return 'ai', ['help'], ""

        # Case 2: /ai with subcommands
        ai_match = re.match(r'^/ai\s+(\w+)(?:\s+(.*))?$', content, re.IGNORECASE)
        if ai_match:
            subcmd = ai_match.group(1).lower()
            args = ai_match.group(2) or ""
            return 'ai', [subcmd], args.strip()

        # Case 3: Legacy direct subcommands (/help etc)
        subcommands = [
            word[1:].lower()
            for word in content.split()
            if word.startswith('/')
        ]
        cleaned = re.sub(r'^/\w+\s*', '', content).strip()

        return None, subcommands, cleaned

    def remove_subcommands(self, content, subcommands):
        """
        Removes subcommands from the content string, returning only the "plain" text.
        """
        self.logger.debug("Removing subcommands %s from content: '%s'", subcommands, content)
        for subcommand in subcommands:
            content = re.sub(f"!{subcommand} ", "", content, flags=re.IGNORECASE).strip()
            content = re.sub(f"!{subcommand}", "", content, flags=re.IGNORECASE).strip()
        self.logger.debug("Content after removal: '%s'", content)
        return content

    # ----- Context and Whitelist Commands -----

    def process_set(self, client, msg, subcommands, content):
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

    def process_unset(self, client, msg, subcommands, content):
        self.logger.info("process_unset called by sender %s with content: %s", msg.get('sender_email'),
                         content)
        chunks = content.strip().split()
        if len(chunks) < 2:
            self.logger.warning("Not enough arguments to !unset command: %s", content)
            return
        context_name = chunks[1].lower()
        if self.permissions_set_context == "admin" and not self.zulip_client.msg_sent_by_admin(msg):
            self.logger.warning("Non-admin tried to unset context: %s", context_name)
            self.zulip_client.send_reply("Sorry, only admins can un/set contexts", msg)
            return
        self.db.delete_context(context_name)
        self.logger.info("Unset context: %s", context_name)
        self.zulip_client.send_reply(f"I have unset !{context_name}", msg)

    def route_command(self, msg, subcommands, content):
        """Dynamic command routing"""
        cmd = subcommands[0].lower()
        if cmd not in self.commands:
            # self._send_usage(msg)
            return

        try:
            self.commands[cmd].handle(msg, subcommands, content)
        except Exception as e:
            self.logger.error(f"Error processing command {cmd}: {str(e)}")
            # self.send_reply(msg, "❌ Error processing command")

    # ----- AI Provider/Model Command -----

    def process_ai(self, client, msg, subcommands, content):
        """
        Handle /ai subcommands.
        Usage:
          /ai providers               -> List all providers
          /ai provider [name]         -> Show/set provider
          /ai models                  -> List models for current provider
          /ai model [name]            -> Show/set model for current provider
        """
        self.logger.info("process_ai called by sender %s with content: %s", msg.get('sender_email'),
                         content)
        chunks = content.strip().split()
        self.logger.debug("chunks: %s", chunks)
        # Allow both: "!ai models" or just "models"
        if chunks and chunks[0].lower() == "/ai":
            chunks = chunks[1:]
        if not chunks:
            self.logger.warning("Not enough arguments for !ai command: %s", content)
            self.zulip_client.send_reply("Usage: !ai [providers|provider|models|model] [value]", msg)
            return

        cmd = chunks[0].lower()
        provider_key = self.db.get_user_setting("ai_provider") or "ovhcloud"
        provider_handler = self.providers.get(provider_key, self.providers["ovhcloud"])
        self.logger.debug("AI command: %s, Provider: %s", cmd, provider_key)

    # ----- Command Dispatcher -----

    def handle_command(self, command, **kwargs):
        """
        Route to the right command handler, e.g., 'help', 'set', etc.
        """
        self.logger.debug("handle_command called for command: %s, kwargs: %s", command, kwargs)
        method = getattr(self, f"process_{command}", None)
        if method:
            self.logger.info("Dispatching to handler: process_%s", command)
            return method(**kwargs)
        else:
            self.logger.warning("No handler found for command: %s", command)
        # If no known handler, do nothing or show help (optionally)
