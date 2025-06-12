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
from langchain_openai import ChatOpenAI


class OpenAIBackend:
    """
    OpenAI LLM backend for LangChain. Handles all OpenAI-supported models.
    """
    PROVIDER_KEY = "openai"

    # Static OpenAI model definitions (could be dynamic if required)
    MODELS = {
        "gpt-4-turbo"  : {"model_name": "gpt-4-turbo"},
        "gpt-3.5-turbo": {"model_name": "gpt-3.5-turbo"},
    }

    def __init__(self, api_key: str):
        self.logger = logging.getLogger(__name__)
        self.api_key = api_key
        self.logger.info("[OpenAIBackend] Initialized with provided API key.")

    def build_llm(self, model_name: str, prompt) -> ChatOpenAI:
        """
        Constructs and returns a ChatOpenAI instance for the given model name.
        """
        self.logger.info(f"[OpenAIBackend] Building LLM for model: {model_name}")
        if model_name not in self.MODELS:
            self.logger.error(f"Requested unknown OpenAI model: {model_name}")
            raise ValueError(f"Unknown OpenAI model: {model_name}")
        # https://python.langchain.com/docs/integrations/chat/openai/
        # https://python.langchain.com/docs/integrations/llms/openai/
        # https://python.langchain.com/docs/integrations/text_embedding/
        llm = ChatOpenAI(model_name=model_name, api_key=self.api_key, max_tokens=4096)
        self.logger.debug(f"[OpenAIBackend] Created ChatOpenAI instance for '{model_name}'")
        return llm

    def list_models(self):
        """
        Lists all available OpenAI models.
        """
        self.logger.info("[OpenAIBackend] Listing all supported OpenAI models.")
        return list(self.MODELS.keys())

    def get_model_info(self, model_name: str):
        """
        Retrieves info for the specified OpenAI model.
        """
        self.logger.info(f"[OpenAIBackend] Getting info for model: {model_name}")
        return self.MODELS.get(model_name)

    def is_model_valid(self, model_name: str) -> bool:
        """
        Returns True if the specified model_name is available in OpenAI.
        """
        valid = model_name in self.MODELS
        self.logger.debug(f"[OpenAIBackend] Model '{model_name}' valid: {valid}")
        return valid
