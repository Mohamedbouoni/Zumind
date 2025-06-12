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
        self.logger = logging.getLogger(__name__)
        self.logger.info("Initialized ZulipBotClient with email '%s'", self.email)

    def send_reply(self, reply: str, message: Dict[str, Any]) -> int:
        """
        Send a reply to a Zulip message. Handles both private and stream messages.
        """
        try:
            msg_type = message.get("type")
            self.logger.info(
                f"Preparing to send reply. Message type: {msg_type}, To: {message.get('display_recipient')}")

            if msg_type == "private":
                recipient_emails = [r["email"] for r in message["display_recipient"]]
                response = {
                    "type"   : "private",
                    "to"     : recipient_emails,
                    "content": reply,
                }
                self.logger.info(f"Replying in private to {recipient_emails}")
            elif msg_type == "stream":
                response = {
                    "type"   : "stream",
                    "to"     : message["display_recipient"],
                    "topic"  : message["subject"],
                    "content": reply,
                }
                self.logger.info(
                    f"Replying in stream '{message['display_recipient']}', topic '{message['subject']}'"
                )
            else:
                self.logger.error(f"Unknown message type: {msg_type}")
                # TODO: raise an exception
                return 0

            self.logger.debug(
                f"Reply content (truncated if long): {(reply[:60] + "...") if len(reply) > 100 else reply}")

            result = self.client.update_message(response)
            if result.get("result") != "success":
                self.logger.error(f"Failed to send message. Response: {result}")
                return 0
            else:
                self.logger.info(f"Message sent successfully. Zulip API response: {result}")
                return result.get("id")
        except KeyError as e:
            self.logger.error(f"Missing key in message for send_reply: {e}")
        except Exception as exc:
            self.logger.error("Exception while sending Zulip message reply.")
            self.logger.exception(exc)

    def get_user_by_id(self, user_id: int) -> Any:
        self.logger.info(f"Fetching Zulip user by ID: {user_id}")
        return self.client.get_user_by_id(user_id)

    def is_admin(self, msg):
        """
        Checks if the message sender is an admin.
        """
        sender_id = msg.get("sender_id")
        self.logger.debug("Checking admin status for sender_id: %s", sender_id)
        member = self.get_user_by_id(sender_id)
        is_admin = member.get("user", {}).get("is_admin")
        self.logger.debug("is_admin=%s", is_admin)
        return is_admin

    def call_on_each_event(self, handler):
        self.logger.info("Entering Zulip event loop with handler.")
        self.client.call_on_each_event(handler)
