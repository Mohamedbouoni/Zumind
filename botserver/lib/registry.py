# ===============================================================
#  Created by:   RIADVICE SUARL
#  Author:       Ghazi Triki
#  Contact:      devops@riadvice.tn
#  Copyright:    2025 RIADVICE SUARL (c)
#  All rights reserved. You may not use, distribute, or modify
#  this code in source or binary form without the express
#  written permission of RIADVICE SUARL.BotAIProvider
# ===============================================================
import logging

from botserver.lib.providers.openai import OpenAIProvider
from botserver.lib.providers.ovhcloud import OVHCloudProvider


class AIBackendRegistry:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.providers = {
            "ovhcloud": OVHCloudProvider(),
            "openai"  : OpenAIProvider()
        }
        self.logger.info("Initialized AI backends: %s", list(self.providers.keys()))
