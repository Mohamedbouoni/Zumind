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

from botserver.lib.providers.openai import OpenAIProvider
from botserver.lib.providers.ovhcloud import OVHCloudProvider
from botserver.lib.providers.stability import StabilityProvider


class AIBackendRegistry:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.providers = {
            "ovhcloud" : OVHCloudProvider(),
            "openai"   : OpenAIProvider(),
            "stability": StabilityProvider()
        }

        self.logger.info(f"Initialized AI backends: {list(self.providers.keys())}")
