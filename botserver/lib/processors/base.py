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
from abc import ABC, abstractmethod

from botserver.lib.zulip_client import ZulipBotClient


class BaseFileProcessor(ABC):
    def __init__(self, zulip_client: ZulipBotClient, file):
        from botserver.lib.bot_ai import BotAI
        self.logger = logging.getLogger(__name__)
        self.zulip_client = zulip_client
        self.providers = BotAI.get_providers()
        self.file = file

    @abstractmethod
    def process(self) -> str:
        """Process the file"""
        pass
