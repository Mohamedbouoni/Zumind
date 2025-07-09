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

from langchain_core.messages import AIMessage

from botserver.lib.session_ai import SessionAI

logger = logging.getLogger(__name__)


class ProviderBase:
    """
    Abstract base class for AI providers. All backends must implement these methods.
    https://python.langchain.com/docs/integrations/providers/all/
    """

    def build_llm(self, model_name, session_ai: SessionAI):
        """
        Should return an initialized LLM for the backend.
        """
        logger.error("build_llm() called directly. Must be implemented by subclass.")
        raise NotImplementedError("Provider must implement build_llm().")

    def list_models(self):
        """
        Should return a list of supported models for the backend.
        """
        logger.error("list_models() called directly. Must be implemented by subclass.")
        raise NotImplementedError("Provider must implement list_models().")

    def get_model_info(self, model_name):
        """
        Should return a dict/info about a specific model.
        """
        logger.error("get_model_info() called directly. Must be implemented by subclass.")
        raise NotImplementedError("Provider must implement get_model_info().")

    def is_model_valid(self, model_name):
        """
        Returns True if the model_name is valid for this provider, else False.
        """
        logger.debug(f"Checking model validity for '{model_name}'.")
        raise NotImplementedError("Provider must implement is_model_valid().")

    def extract_zulip_message(self, result: AIMessage):
        """
        Should return a raw result to be sent to zulip.
        """
        logger.error("extract_zulip_message() called directly. Must be implemented by subclass.")
        raise NotImplementedError("Provider must implement extract_zulip_message().")

    def is_chat_model(self, model_name):
        """
        Should return if the used model is a chat model
        """
        logger.error("is_chat_model() called directly. Must be implemented by subclass.")
        raise NotImplementedError("Provider must implement is_chat_model().")

    def is_image_generation(self, model_name):
        """
        Should return if the used model is an image generation model
        """
        logger.error("is_image_generation() called directly. Must be implemented by subclass.")
        raise NotImplementedError("Provider must implement is_image_generation().")

    def save_ai_metadata(self):
        logger.error("save_ai_metadata() called directly. Must be implemented by subclass.")
        raise NotImplementedError("Provider must implement save_ai_metadata().")
