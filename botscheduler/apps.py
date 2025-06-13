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


class BotschedulerConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'botscheduler'

    def ready(self):
        # Import signals and tasks when app is ready
        import botscheduler.signals
        import botscheduler.tasks