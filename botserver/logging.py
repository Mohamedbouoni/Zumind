# ===============================================================
#  Created by:   RIADVICE SUARL
#  Author:       Ghazi Triki
#  Contact:      devops@riadvice.tn
#  Copyright:    2025 RIADVICE SUARL (c)
#  All rights reserved. You may not use, distribute, or modify
#  this code in source or binary form without the express
#  written permission of RIADVICE SUARL.
# ===============================================================
import os
import sys
import logging
from logging.handlers import RotatingFileHandler


class BotLogger:
    """
    Sets up advanced logging for the bot with color support and rotating file handler.
    """

    def __init__(self, log_file="zulip_ovhai_bot.log", env_var="LOGLEVEL", default_level="INFO"):
        loglevel = os.environ.get(env_var, default_level).upper()

        formatter = logging.Formatter(
            "[%(asctime)s] %(levelname)s | %(name)s | %(message)s",
            "%Y-%m-%d %H:%M:%S"
        )

        file_handler = RotatingFileHandler(
            log_file, maxBytes=5 * 1024 * 1024, backupCount=5
        )
        file_handler.setFormatter(formatter)

        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setFormatter(formatter)

        # Remove all previous handlers (to avoid duplicate logs)
        for handler in logging.root.handlers[:]:
            logging.root.removeHandler(handler)

        logging.basicConfig(
            level=getattr(logging, loglevel, logging.INFO),
            handlers=[file_handler, console_handler]
        )

        logging.info(f"Logging configured. Log file: {log_file}. Level: {loglevel}")
