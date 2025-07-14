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
import os

from botserver.lib.zulip_client import ZulipBotClient
from botserver.version import VersionInfo


class BotConfig:
    """
    Loads and stores bot configuration from environment variables and Zulip client.
    """

    def __init__(self, zulip_client: ZulipBotClient):
        self.logger = logging.getLogger(__name__)
        self.logger.info("Loading bot configuration from environment variables and Zulip client.")
        self.VERSION = VersionInfo().display_version()

        self.DEFAULT_PROVIDER = os.environ.get("DEFAULT_PROVIDER")
        self.DEFAULT_MODEL = os.environ.get("DEFAULT_MODEL")
        self.AI_TEMPERATURE = os.environ.get("AI_TEMPERATURE")
        self.AI_MAX_TOKENS = os.environ.get("AI_MAX_TOKENS")
        self.PERMISSIONS_SET_CONTEXT = os.environ.get("PERMISSIONS_SET_CONTEXT")
        self.BOT_NAME = os.environ.get("BOT_NAME")
        self.BOT_PROMPT = os.environ.get("BOT_PROMPT")

        self.OVH_AI_ACCESS_TOKEN = os.environ.get("OVH_AI_ACCESS_TOKEN")
        self.OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY")
        self.STABILITY_API_KEY = os.environ.get("STABILITY_API_KEY")

        self.DISABLED_COMMANDS = os.environ.get("DISABLED_COMMANDS").split(',')

        self.USER_MAX_TOKENS = int(os.environ.get("USER_MAX_TOKENS"))

        self.logger.info("BotConfig loaded successfully.")
