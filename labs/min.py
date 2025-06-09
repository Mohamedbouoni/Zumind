# ===============================================================
#  Created by:   RIADVICE SUARL
#  Author:       Ghazi Triki
#  Contact:      devops@riadvice.tn
#  Copyright:    2025 RIADVICE SUARL (c)
#  All rights reserved. You may not use, distribute, or modify
#  this code in source or binary form without the express
#  written permission of RIADVICE SUARL.
# ===============================================================
import zulip
import logging

logging.basicConfig(level=logging.DEBUG)
client = zulip.Client(config_file="../.zuliprc")

def handle_message(event):
    logging.info(f"Received event: {event}")

if __name__ == "__main__":
    logging.info("Bot started.")
    result = client.get_profile()
    logging.debug(result)
    client.call_on_each_event(handle_message, event_types=["message"])
