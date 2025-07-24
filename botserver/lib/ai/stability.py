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

import requests
import json
from requests import Response

from botserver.containers import injector
from botserver.lib.ai.base import ProviderBase
from botserver.lib.config import BotConfig
from botserver.lib.session_ai import SessionAI


class StabilityBackend(ProviderBase):
    PROVIDER_KEY = "stability"

    MODELS = {
        "ultra": {"model_name" : "ultra",
                  "enabled"    : True,
                  "description": "Our most advanced text to image generation service, Stable Image Ultra creates the highest quality images with unprecedented prompt understanding. Ultra excels in typography, complex compositions, dynamic lighting, vibrant hues, and overall cohesion and structure of an art piece. Made from the most advanced models, including Stable Diffusion 3.5, Ultra offers the best of the Stable Diffusion ecosystem.",
                  "type"       : "text2image"},
        "core" : {"model_name" : "core",
                  "enabled"    : True,
                  "description": "Our primary service for text-to-image generation, Stable Image Core represents the best quality achievable at high speed. No prompt engineering is required! Try asking for a style, a scene, or a character, and see what you get.",
                  "type"       : "text2image"},
        "sd3"  : {"model_name" : "sd3",
                  "enabled"    : True,
                  "description": "Generate using Stable Diffusion 3.5 models, Stability AI latest base model.",
                  "type"       : "text2image"}
    }

    def __init__(self):
        self.logger = logging.getLogger(__name__)
        bot_config: BotConfig = injector().config()
        self.api_key = bot_config.STABILITY_API_KEY
        self.logger.info("Initialized with provided API key.")

    def build_llm(self, model_name, session_ai: SessionAI):
        self.logger.info(f"No LLM required for {self.PROVIDER_KEY}")
        return

    def list_models(self):
        """
        Lists all available Stability models.
        """
        self.logger.info("Listing all supported Stability models.")
        return list(self.MODELS.keys())

    def is_chat_model(self, model_name):
        return False

    def is_image_generation(self, model_name):
        return True

    def send_raw_api_call(self, content, session_ai: SessionAI) -> Response:
        response = requests.post(
            f"https://api.stability.ai/v2beta/stable-image/generate/{session_ai.ai_model}",
            headers={
                "authorization": f"Bearer {self.api_key}",
                "accept"       : "image/*"
            },
            files={"none": ''},
            data={
                "prompt"       : f"{content}",
                "output_format": "png",
            },
        )

        if response.status_code != 200:
            raise Exception(str(response.json()))

        return response

    def extract_zulip_file(self, result: Response):
        if result.headers.get("content-type") == "image/png":
            return result.headers.get("x-request-id") + ".png", result.content
        return None
