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


class OpenAIProvider:
    """
    OpenAIProvider handles model information and validation for OpenAI LLMs.
    """
    # Display Name: model_name (OpenAI does not require endpoint URL)
    # https://platform.openai.com/docs/models
    _models = {
        "gpt-4-turbo"  : {"model_name" : "gpt-4-turbo",
                          "name"       : "gpt-4-turbo",
                          "enabled"    : True,
                          "description": "GPT-4 Turbo is the next generation of GPT-4, an older high-intelligence GPT model. It was designed to be a cheaper, better version of GPT-4. Today, we recommend using a newer model like GPT-4o.",
                          "type"       : "chat"},
        "gpt-3.5-turbo": {"model_name" : "gpt-3.5-turbo",
                          "name"       : "gpt-3.5-turbo",
                          "enabled"    : True,
                          "description": "GPT-3.5 Turbo models can understand and generate natural language or code and have been optimized for chat using the Chat Completions API but work well for non-chat tasks as well. As of July 2024, use gpt-4o-mini in place of GPT-3.5 Turbo, as it is cheaper, more capable, multimodal, and just as fast. GPT-3.5 Turbo is still available for use in the API.",
                          "type"       : "chat"},
        "gpt-image-1"  : {"model_name" : "gpt-image-1",
                          "name"       : "gpt-image-1",
                          "enabled"    : True,
                          "description": "GPT Image 1 is our new state-of-the-art image generation model. It is a natively multimodal language model that accepts both text and image inputs, and produces image outputs.",
                          "type"       : "text2image"}
    }

    MODELS_JSON_PATH = os.path.join("resources", "openai_models.json")

    def __init__(self):
        self.logger = logging.getLogger(__name__)

    def list_models(self):
        self.logger.info("Listing all available OpenAI models")
        models = list(self._models.keys())
        self.logger.debug(f"Model list: {models}", )
        return models

    def is_model_valid(self, name):
        self.logger.info(f"Checking if model '{name}' is valid")
        is_valid = name in self._models
        self.logger.debug(f"Model '{name}' valid: {is_valid}")
        return is_valid

    def get_model_by_value(self, value):
        """Resolves an OpenAI model from user input by:
        1. Integer index (1-based)
        2. Model 'name' (case-insensitive)
        """
        models_list = list(self._models.values())

        # Handle 1-based index
        if isinstance(value, int) or (isinstance(value, str) and value.isdigit()):
            idx = int(value) - 1
            if 0 <= idx < len(models_list):
                return models_list[idx]

        # Handle model name (case-insensitive)
        if isinstance(value, str):
            value_lower = value.strip().lower()
            for model in models_list:
                if model["name"].lower() == value_lower:
                    return model

        # If no model found
        raise ValueError(f"Could not resolve model from value: {value}")

    def get_model_info(self, name):
        self.logger.info(f"Fetching model info for: '{name}'", )
        model_info = self._models.get(name)
        if model_info is None:
            self.logger.warning(f"Model '{name}' not found in OpenAIProvider.")
        else:
            self.logger.debug(f"Model info for '{name}': {model_info}")
        return model_info
