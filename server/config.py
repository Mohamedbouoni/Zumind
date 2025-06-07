# ===============================================================
#  Created by:   RIADVICE SUARL
#  Author:       Ghazi Triki
#  Contact:      devops@riadvice.tn
#  Copyright:    2025 RIADVICE SUARL (c)
#  All rights reserved. You may not use, distribute, or modify
#  this code in source or binary form without the express
#  written permission of RIADVICE SUARL.
# ===============================================================
import os
import logging
from typing import Set, Any


class BotConfig:
    """
    Loads and stores bot configuration from environment variables and Zulip client.
    """

    def __init__(self, client: Any):
        self.logger = logging.getLogger("config.BotConfig")
        self.logger.info("Loading bot configuration from environment variables and Zulip client.")

        self.PERMISSIONS_SET_CONTEXT = os.environ.get("PERMISSIONS_SET_CONTEXT", "admin")
        self.BOT_NAME = os.environ.get("BOT_NAME", "RIA-GPT")
        self.VERSION = "2.0.0"

        WHITELISTED_USERS = os.environ.get("WHITELISTED_USERS", client.email)
        self.whitelisted_users_set: Set[str] = set(WHITELISTED_USERS.split(","))
        self.whitelisted_users_set.add(client.email)
        self.logger.debug(f"Whitelisted users: {self.whitelisted_users_set}")

        self.MODEL_NAME = os.environ.get("OVH_AI_ENDPOINTS_MODEL_NAME")
        self.API_KEY = os.environ.get("OVH_AI_ENDPOINTS_ACCESS_TOKEN")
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
