import logging
from typing import Any, Dict

class SessionManager:
    """
    Responsible for generating session IDs based on message context.
    """
    @staticmethod
    def get_session_id(msg: Dict[str, Any]) -> str:
        if msg["type"] == "private":
            session_id = msg["sender_email"]
        else:
            session_id = f"{msg['display_recipient']}:{msg.get('subject', '')}"
        logging.info(f"[SESSION] Generated session_id: {session_id!r} from msg: {msg}")
        return session_id
