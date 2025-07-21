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

from botserver.lib.commands.base import ZulipAICommand
from botserver.lib.session_ai import SessionAI
from botserver.lib.zulip_client import ZulipBotClient


class CommandRouter:
    """
    Routes and executes commands sent to the Zulip bot.
    Handles admin, context, and AI provider/model selection logic.
    """

    def __init__(self, zulip_client: ZulipBotClient, bot_name: str, permissions_set_context):
        self.logger = logging.getLogger(__name__)
        self.zulip_client = zulip_client
        self.bot_name = bot_name
        self.permissions_set_context = permissions_set_context
        self.commands = self._discover_commands()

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
                    commands[obj.command_name] = obj(self.zulip_client)

        return commands

    # ----- Utility Methods -----

    def get_subcommands(self, content):
        """
        Enhanced Zulip command parser with /ai handling for multiline commands
        Returns: (main_command, subcommands, cleaned_content)
        """
        content = content.strip()

        # Case 1: Standalone /ai command (show help)
        if content.lower() == '/ai':
            return 'ai', ['help'], ""

        # Case 2: /ai with subcommands (handling multiline)
        ai_match = re.match(
            r'^(?:/ai\s*)(.*)',
            content,
            flags=re.IGNORECASE | re.DOTALL
        )
        if ai_match:
            # Extract subcommands and arguments ignoring newlines and extra whitespace
            subcommands_content = ai_match.group(1)
            subcommands = re.findall(r'\S+', subcommands_content)
            return 'ai', subcommands, ""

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
        self.logger.debug(f"Removing subcommands {subcommands} from content: '{content}'")
        for subcommand in subcommands:
            content = re.sub(f"!{subcommand} ", "", content, flags=re.IGNORECASE).strip()
            content = re.sub(f"!{subcommand}", "", content, flags=re.IGNORECASE).strip()
        self.logger.debug(f"Content after removal: '{content}'")
        return content

    def route_command(self, msg, subcommands, content, session_ai: SessionAI):
        """Dynamic command routing"""
        cmd = subcommands[0].lower()

        from botserver.containers import injector
        if cmd in injector().config().DISABLED_COMMANDS:
            # Say command is disabled
            return

        if cmd not in self.commands:
            # self._send_usage(msg)
            return

        try:
            self.commands[cmd].handle(msg, subcommands, content, session_ai)
        except Exception as e:
            self.logger.error(f"Error processing command {cmd}: {str(e)}")
            # self.send_reply(msg, "❌ Error processing command")

    # ----- Command Dispatcher -----

    def handle_command(self, command, **kwargs):
        """
        Route to the right command handler, e.g., 'help', 'set', etc.
        """
        self.logger.debug(f"handle_command called for command: {command}, kwargs: {kwargs}")
        method = getattr(self, f"process_{command}", None)
        if method:
            self.logger.info(f"Dispatching to handler: process_{command}")
            return method(**kwargs)
        else:
            self.logger.warning(f"No handler found for command: {command}")
        # If no known handler, do nothing or show help (optionally)
