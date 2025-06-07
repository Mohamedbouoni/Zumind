import logging
from typing import Any, Dict

class SessionManager:
    """
    Handles session ID generation for conversations, used for context/memory.
    """
    @staticmethod
    def get_session_id(msg: Dict[str, Any]) -> str:
        """
        Returns a unique session id for a Zulip message context.
        - Private: uses sender email
        - Stream: uses stream+topic
        """
        if msg["type"] == "private":
            session_id = msg["sender_email"]
        else:
            stream = msg.get('display_recipient')
            topic = msg.get('subject', '')
            session_id = f"{stream}:{topic}"
        logging.info(f"[SESSION] Generated session_id: {session_id!r} from msg: {msg}")
        return session_id
