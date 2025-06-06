# utils/logging.py

import os
import sys
import logging
from logging.handlers import RotatingFileHandler

class BotLogger:
    def __init__(self, log_file="zulip_ovhai_bot.log", env_var="LOGLEVEL", default_level="INFO"):
        loglevel = os.environ.get(env_var, default_level).upper()
        formatter = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s")

        log_handler = RotatingFileHandler(
            log_file, maxBytes=2 * 1024 * 1024, backupCount=3
        )
        log_handler.setFormatter(formatter)

        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setFormatter(formatter)

        # Remove all handlers if already configured
        for handler in logging.root.handlers[:]:
            logging.root.removeHandler(handler)

        logging.basicConfig(
            level=getattr(logging, loglevel, logging.INFO),
            handlers=[log_handler, console_handler]
        )
        logging.info("Logging setup complete. Level: %s", loglevel)
        self.logger = logging.getLogger("ZulipBot")  # Optionally: set a named logger

    def get_logger(self):
        return self.logger

