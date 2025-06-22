# ===============================================================
#  Created by:   RIADVICE SUARL
#  Author:       Ghazi Triki
#  Contact:      devops@riadvice.tn
#  Copyright:    2025 RIADVICE SUARL (c)
#  All rights reserved. You may not use, distribute, or modify
#  this code in source or binary form without the express
#  written permission of RIADVICE SUARL.
# ===============================================================
from botserver.models import BotConfig


class BotContext:
    def __init__(self):
        self.data = "data"

    def get_context_config(self, key: str, context_name: str = "global"):
        return BotConfig.objects.get_config(key, context_name)

    def prepare_config(self):
        return None
