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
from typing import Any, Dict


class ZulipBotClient:
    """
    Encapsulates all Zulip API interactions for this bot instance.
    """

    def __init__(self, config_file: str = ".zuliprc"):
        self.client = zulip.Client(config_file=config_file)
        self.email = self.client.email
        logging.info("Initialized ZulipBotClient with email '%s'", self.email)

    def send_reply(self, reply: str, message: Dict[str, Any]) -> None:
        """
        Send a reply to a Zulip message. Handles both private and stream messages.
        """
        try:
            msg_type = message.get("type")
            logging.info(f"Preparing to send reply. Message type: {msg_type}, To: {message.get('display_recipient')}")

            if msg_type == "private":
                recipient_emails = [r["email"] for r in message["display_recipient"]]
                response = {
                    "type"   : "private",
                    "to"     : recipient_emails,
                    "content": reply,
                }
                logging.info(f"Replying in private to {recipient_emails}")
            elif msg_type == "stream":
                response = {
                    "type"   : "stream",
                    "to"     : message["display_recipient"],
                    "topic"  : message["subject"],
                    "content": reply,
                }
                logging.info(
                    f"Replying in stream '{message['display_recipient']}', topic '{message['subject']}'"
                )
            else:
                logging.error(f"Unknown message type: {msg_type}")
                return

            content_preview = (reply[:100] + "...") if len(reply) > 100 else reply
            logging.debug(f"Reply content (truncated if long): {content_preview}")

            result = self.client.send_message(response)
            if result.get("result") != "success":
                logging.error(f"Failed to send message. Response: {result}")
            else:
                logging.info(f"Message sent successfully. Zulip API response: {result}")
        except KeyError as e:
            logging.error(f"Missing key in message for send_reply: {e}")
        except Exception as exc:
            logging.error("Exception while sending Zulip message reply.")
            logging.exception(exc)

    def get_user_by_id(self, user_id: int) -> Any:
        logging.info(f"Fetching Zulip user by ID: {user_id}")
        return self.client.get_user_by_id(user_id)

    def call_on_each_event(self, handler):
        logging.info("Entering Zulip event loop with handler.")
        self.client.call_on_each_event(handler)
