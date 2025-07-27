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
from typing import Any, Dict

from botserver.lib.context import BotContext
from botserver.models.constants import ConfigKey


class SessionAI:

    def __init__(self, msg: Dict[str, Any], clean_content: str):
        from botserver.containers import injector
        from botserver.lib.bot_ai import BotAI

        self.logger = logging.getLogger(__name__)

        self.msg = msg
        self.original_message = msg.get('content')
        self.clean_message = clean_content
        self.session_id = None
        self.ai_provider = None
        self.ai_model = None
        self.ai_prompt = None
        self.ai_temperature = None
        self.ai_max_tokens = None
        self.zulip_sender_id = None
        self.is_zulip_admin = None
        self.files = None
        self.files_context = None

        self.context: BotContext = injector().context()
        self.bot_ai = BotAI(self)  # Safe to call now

    """
    Handles session ID generation for conversations, used for context/memory.
    """

    def get_session_id(self) -> str:
        """
        Returns a structured, stable session ID for Zulip messages.

        Formats:
        - Private: "<private>id1-id2-id3" (sorted user IDs)
        - Stream:  "<stream>stream_name:<topic>topic_name"

        Design notes:
        - No character replacements (Zulip allows colons/Unicode)
        - Avoids using sender email (unstable for privacy/consistency)
        - Structured tokens help easy reverse parsing and debugging
        """
        if not self.session_id:
            if self.msg["type"] == "private":
                recipient_ids = sorted(user["id"] for user in self.msg["display_recipient"])
                self.session_id = f"<private>{'-'.join(map(str, recipient_ids))}</private>"
            else:
                stream_name = self.msg["display_recipient"]  # Always a string in stream messages
                topic = self.msg["subject"]  # Fallback still good
                self.session_id = f"<stream>{stream_name}</stream>::<topic>{topic}</topic>"

            logging.info(f"Generated session_id: {self.session_id}")
        return self.session_id

    def make_llm_ready(self):
        self.bot_ai.fetch_data_and_build_llm()

    def get_ai_provider(self) -> str:
        if not self.ai_provider:
            self.ai_provider = self.context.get_context_config(ConfigKey.PROVIDER, self.get_session_id())
        return self.ai_provider

    def get_ai_model(self) -> str:
        if not self.ai_model:
            self.ai_model = self.context.get_context_config(ConfigKey.MODEL, self.get_session_id())
        return self.ai_model

    def get_ai_prompt(self) -> str:
        # Prompt can be changed on the fly !
        self.ai_prompt = self.context.get_context_config(ConfigKey.PROMPT, self.get_session_id())
        return self.ai_prompt.replace("{{BOT_NAME}}", self.context.container.config().BOT_NAME)

    def get_ai_temperature(self) -> str:
        if not self.ai_temperature:
            self.ai_temperature = self.context.get_context_config(ConfigKey.TEMPERATURE, self.get_session_id())
        return self.ai_temperature

    def get_ai_max_tokens(self) -> str:
        if not self.ai_max_tokens:
            self.ai_max_tokens = self.context.get_context_config(ConfigKey.MAX_TOKENS, self.get_session_id())
        return self.ai_max_tokens

    def get_zulip_sender_id(self) -> int:
        return self.msg.get('sender_id')

    def get_zulip_message_id(self) -> str:
        return self.msg.get('id')
