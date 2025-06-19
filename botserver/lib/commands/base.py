# ===============================================================
#  Created by:   RIADVICE SUARL
#  Author:       Ghazi Triki
#  Contact:      devops@riadvice.tn
#  Copyright:    2025 RIADVICE SUARL (c)
#  All rights reserved. You may not use, distribute, or modify
#  this code in source or binary form without the express
#  written permission of RIADVICE SUARL.
# ===============================================================
from abc import ABC, abstractmethod
import inspect

from botserver.lib.bot_ai import BotAI
from botserver.lib.zulip_client import ZulipBotClient


class ZulipAICommand(ABC):
    def __init__(self, bot: BotAI, zulip_client: ZulipBotClient):
        self.bot = bot
        self.logger = bot.logger
        self.db = bot.db
        self.zulip_client = zulip_client
        self.providers = BotAI.get_providers()

    @property
    @abstractmethod
    def command_name(self) -> str:
        """The main command trigger (e.g. 'providers')"""
        pass

    @abstractmethod
    def handle(self, msg: dict, subcommands: list, content: str) -> None:
        """Process the command"""
        pass

    def send_reply(self, msg: dict, response: str) -> None:
        """Helper method for standardized replies"""
        self.zulip_client.send_reply(response, msg)

    @classmethod
    def get_subcommands(cls) -> dict:
        """Auto-discover available commands"""
        return {
            name: obj for name, obj in inspect.getmembers(cls)
            if name.startswith('handle_') and callable(obj)
        }
