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


class OpenAIProvider:
    """
    OpenAIProvider handles model information and validation for OpenAI LLMs.
    """
    # Display Name: model_name (OpenAI does not require endpoint URL)
    _models = {
        "gpt-4-turbo"  : ("gpt-4-turbo", None),
        "gpt-3.5-turbo": ("gpt-3.5-turbo", None),
        # You can add other OpenAI models here as needed
    }

    def __init__(self, db):
        self.logger = logging.getLogger(__name__)
        self.db = db
        self.logger.debug("Initialized with db: %s", db)

    def list_models(self):
        self.logger.info("Listing all available OpenAI models")
        models = list(self._models.keys())
        self.logger.debug("Model list: %s", models)
        return models

    def is_model_valid(self, name):
        self.logger.info("Checking if model '%s' is valid", name)
        is_valid = name in self._models
        self.logger.debug("Model '%s' valid: %s", name, is_valid)
        return is_valid

    def get_model_info(self, name):
        self.logger.info("Fetching model info for: '%s'", name)
        model_info = self._models.get(name)
        if model_info is None:
            self.logger.warning("Model '%s' not found in OpenAIProvider.", name)
        else:
            self.logger.debug("Model info for '%s': %s", name, model_info)
        return model_info
