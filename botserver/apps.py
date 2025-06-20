# ===============================================================
#  Created by:   RIADVICE SUARL
#  Author:       Ghazi Triki
#  Contact:      devops@riadvice.tn
#  Copyright:    2025 RIADVICE SUARL (c)
#  All rights reserved. You may not use, distribute, or modify
#  this code in source or binary form without the express
#  written permission of RIADVICE SUARL.
# ===============================================================
from django.apps import AppConfig
from botserver import container

class BotServerConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'botserver'

    def ready(self):
        # Initialize your DI container here
        from botserver import containers
        container.wire(
            modules=[
                "botserver",
                "botserver.lib",
                "botserver.lib.ai",
                "botserver.lib.commands",
                "botserver.lib.providers"
            ])
