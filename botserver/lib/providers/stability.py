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


class StabilityProvider:
    PROVIDER_KEY = "stability"

    _models = {
        "ultra": {"model_name" : "ultra",
                  "name"       : "ultra",
                  "enabled"    : True,
                  "description": "Our most advanced text to image generation service, Stable Image Ultra creates the highest quality images with unprecedented prompt understanding. Ultra excels in typography, complex compositions, dynamic lighting, vibrant hues, and overall cohesion and structure of an art piece. Made from the most advanced models, including Stable Diffusion 3.5, Ultra offers the best of the Stable Diffusion ecosystem.",
                  "type"       : "text2image"},
        "core" : {"model_name" : "core",
                  "name"       : "core",
                  "enabled"    : True,
                  "description": "Our primary service for text-to-image generation, Stable Image Core represents the best quality achievable at high speed. No prompt engineering is required! Try asking for a style, a scene, or a character, and see what you get.",
                  "type"       : "text2image"},
        "sd3"  : {"model_name" : "sd3",
                  "name"       : "sd3",
                  "enabled"    : True,
                  "description": "Generate using Stable Diffusion 3.5 models, Stability AI latest base model.",
                  "type"       : "text2image"}
    }

    def __init__(self):
        self.logger = logging.getLogger(__name__)
        return

    def list_models(self):
        self.logger.info("Listing all available OpenAI models")
        models = list(self._models.keys())
        self.logger.debug(f"Model list: {models}", )
        return models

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
                if model.get("model_name").lower() == value_lower:
                    return model

        # If no model found
        raise ValueError(f"Could not resolve model from value: {value}")
