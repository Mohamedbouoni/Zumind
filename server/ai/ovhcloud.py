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
from langchain_mistralai import ChatMistralAI


class OVHCloudBackend:
    """
    OVHCloud LLM backend for LangChain. Supports multiple OVHCloud-hosted models.
    """
    PROVIDER_KEY = "ovhcloud"

    # Define available OVHCloud models and their API endpoints
    MODELS = {
        "DeepSeek-R1-Distill-Llama-70B": {
            "model_name": "DeepSeek-R1-Distill-Llama-70B",
            "endpoint"  : "https://deepseek-r1-distill-llama-70b.endpoints.kepler.ai.cloud.ovh.net/api/openai_compat/v1"
        },
        "Llama-3.1-8B-Instruct"        : {
            "model_name": "Llama-3.1-8B-Instruct",
            "endpoint"  : "https://llama-3-1-8b-instruct.endpoints.kepler.ai.cloud.ovh.net/api/openai_compat/v1"
        }
    }

    def __init__(self, api_key: str):
        self.api_key = api_key
        logging.info("[OVHCloudBackend] Initialized with provided API key.")

    def build_llm(self, model_name: str, prompt) -> ChatMistralAI:
        """
        Constructs and returns a ChatMistralAI instance for the given model name.
        """
        logging.info(f"[OVHCloudBackend] Building LLM for model: {model_name}")
        model_info = self.MODELS.get(model_name)
        if not model_info:
            logging.error(f"Requested unknown OVHCloud model: {model_name}")
            raise ValueError(f"Unknown OVHCloud model: {model_name}")
        llm = ChatMistralAI(
            model=model_info["model_name"],
            api_key=self.api_key,
            endpoint=model_info["endpoint"],
            max_tokens=4096,
            streaming=False
        )
        logging.debug(f"[OVHCloudBackend] Created ChatMistralAI instance for '{model_name}'")
        return llm

    def list_models(self):
        """
        Lists all available OVHCloud models.
        """
        logging.info("[OVHCloudBackend] Listing all supported OVHCloud models.")
        return list(self.MODELS.keys())

    def get_model_info(self, model_name: str):
        """
        Retrieves info (name, endpoint) for the specified model.
        """
        logging.info(f"[OVHCloudBackend] Getting info for model: {model_name}")
        return self.MODELS.get(model_name)

    def is_model_valid(self, model_name: str) -> bool:
        """
        Returns True if the specified model_name is available in OVHCloud.
        """
        valid = model_name in self.MODELS
        logging.debug(f"[OVHCloudBackend] Model '{model_name}' valid: {valid}")
        return valid
