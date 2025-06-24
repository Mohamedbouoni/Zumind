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
from typing import Set

from botserver.lib.zulip_client import ZulipBotClient
from botserver.version import VersionInfo


class BotConfig:
    """
    Loads and stores bot configuration from environment variables and Zulip client.
    """

    def __init__(self, zulip_client: ZulipBotClient):
        self.logger = logging.getLogger(__name__)
        self.logger.info("Loading bot configuration from environment variables and Zulip client.")

        self.DEFAULT_PROVIDER = os.environ.get("DEFAULT_PROVIDER")

        self.PERMISSIONS_SET_CONTEXT = os.environ.get("PERMISSIONS_SET_CONTEXT")
        self.BOT_NAME = os.environ.get("BOT_NAME")
        self.VERSION = VersionInfo().display_version()

        self.whitelisted_users_set: Set[str] = set(
            os.environ.get("WHITELISTED_USERS", zulip_client.client.email).split(","))
        self.whitelisted_users_set.add(zulip_client.client.email)
        self.logger.debug(f"Whitelisted users: {self.whitelisted_users_set}")

        self.MODEL_NAME = os.environ.get("OVH_AI_DEFAULT_MODEL")
        self.API_KEY = os.environ.get("OVH_AI_ACCESS_TOKEN")
        self.MODEL_URL = os.environ.get("OVH_AI_ENDPOINTS_MODEL_URL")
        self.BOT_PROMPT = os.environ.get(
            "BOT_PROMPT",
            "You are an assistant operating within the Zulip platform. Use formal British English. "
            "All responses must be Markdown formatted and include an empty line before the content for readability. "
            "When including code examples, ensure they are properly formatted for Markdown and compatible with Zulip, "
            "using triple backticks (```), the appropriate language identifier (e.g., php, python), and no leading whitespace to avoid rendering issues. "
            "RIADVICE is a BigBlueButton hosting provider. Tailor your responses to reflect RIADVICE's expertise in open-source solutions and technical topics. "
            "Keep your answers as short and concise as possible, focusing on clarity and avoiding lengthy explanations that do not add value. "
            "This helps save database storage and maintain efficient communication.",
        )
        self.logger.info("BotConfig loaded successfully.")
