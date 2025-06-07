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


class OVHCloudProvider:
    """
    OVHCloudProvider handles model information and validation for OVHcloud LLMs.
    Each model has a display name, internal model name, and API endpoint URL.
    """
    _models = {
        # Display Name: (model_name, endpoint_url)
        "DeepSeek-R1-Distill-Llama-70B": (
            "DeepSeek-R1-Distill-Llama-70B",
            "https://deepseek-r1-distill-llama-70b.endpoints.kepler.ai.cloud.ovh.net/api/openai_compat/v1"
        ),
        "Llama-3.1-70B-Instruct"       : (
            "Llama-3.1-70B-Instruct",
            "https://llama-3-1-70b-instruct.endpoints.kepler.ai.cloud.ovh.net/api/openai_compat/v1"
        ),
        # Add additional OVHcloud models here if available
    }

    def __init__(self, db):
        self.db = db
        logging.debug("[OVHCloudProvider] Initialized with db: %s", db)

    def list_models(self):
        logging.info("[OVHCloudProvider] Listing all available OVHcloud models")
        models = list(self._models.keys())
        logging.debug("[OVHCloudProvider] Model list: %s", models)
        return models

    def is_model_valid(self, name):
        logging.info("[OVHCloudProvider] Checking if model '%s' is valid", name)
        is_valid = name in self._models
        logging.debug("[OVHCloudProvider] Model '%s' valid: %s", name, is_valid)
        return is_valid

    def get_model_info(self, name):
        logging.info("[OVHCloudProvider] Fetching model info for: '%s'", name)
        model_info = self._models.get(name)
        if model_info is None:
            logging.warning("[OVHCloudProvider] Model '%s' not found in OVHCloudProvider.", name)
        else:
            logging.debug("[OVHCloudProvider] Model info for '%s': %s", name, model_info)
        return model_info
