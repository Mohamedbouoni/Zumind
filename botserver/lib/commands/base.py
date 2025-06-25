# ===============================================================
#  Created by:   RIADVICE SUARL
#  Author:       Ghazi Triki
#  Contact:      devops@riadvice.tn
#  Copyright:    2025 RIADVICE SUARL (c)
#  All rights reserved. You may not use, distribute, or modify
#  this code in source or binary form without the express
#  written permission of RIADVICE SUARL.
# ===============================================================
import inspect
import logging
from abc import ABC, abstractmethod

from botserver.lib.bot_ai import BotAI
from botserver.lib.session_ai import SessionAI
from botserver.lib.zulip_client import ZulipBotClient


class ZulipAICommand(ABC):
    def __init__(self, zulip_client: ZulipBotClient, session_ai: SessionAI):
        self.logger = logging.getLogger(__name__)
        self.zulip_client = zulip_client
        self.providers = BotAI.get_providers()
        self.session_ai = session_ai

    @property
    @abstractmethod
    def command_name(self) -> str:
        """The main command trigger (e.g. 'providers')"""
        pass

    @abstractmethod
    def handle(self, msg: dict, subcommands: list, content: str, session_ai: SessionAI) -> None:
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
