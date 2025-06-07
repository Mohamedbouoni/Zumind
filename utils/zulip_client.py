import zulip
import logging
from typing import Any, Dict

class ZulipBotClient:
    """
    Handles all interactions with the Zulip API.
    """
    def __init__(self, config_file: str = ".zuliprc"):
        self.client = zulip.Client(config_file=config_file)
        self.email = self.client.email

    def send_reply(self, reply: str, message: Dict[str, Any]) -> None:
        """
        Send a reply to a Zulip message, either private or stream.
        """
        try:
            logging.info(f"Preparing to send a reply. Message type: {message['type']}")
            if message["type"] == "private":
                recipient_emails = [
                    recipient["email"] for recipient in message["display_recipient"]
                ]
                response = {
                    "type": "private",
                    "to": recipient_emails,
                    "content": reply,
                }
                logging.info(f"Sending private message to: {recipient_emails}")
            elif message["type"] == "stream":
                response = {
                    "type": "stream",
                    "to": message["display_recipient"],
                    "topic": message["subject"],
                    "content": reply,
                }
                logging.info(
                    f"Sending stream message to stream: '{message['display_recipient']}', topic: '{message['subject']}'"
                )
            else:
                logging.error(f"Unknown message type: {message['type']}")
                return

            content_preview = reply[:100] + "..." if len(reply) > 100 else reply
            logging.debug(f"Reply content (truncated if long): {content_preview}")
            result = self.client.send_message(response)
            if result.get("result") != "success":
                logging.error(f"Failed to send message. Response: {result}")
            else:
                logging.info(f"Message sent successfully. Response: {result}")
        except KeyError as key_err:
            logging.error(f"Missing key in message: {key_err}")
        except Exception as e:
            logging.error("Error sending message:")
            logging.exception(e)

    def get_user_by_id(self, user_id):
        return self.client.get_user_by_id(user_id)

    def call_on_each_event(self, handler):
        self.client.call_on_each_event(handler)
