# ===============================================================
#  Created by:   RIADVICE SUARL
#  Author:       Ghazi Triki
#  Contact:      devops@riadvice.tn
#  Copyright:    2025 RIADVICE SUARL (c)
#  All rights reserved. You may not use, distribute, or modify
#  this code in source or binary form without the express
#  written permission of RIADVICE SUARL.
# ===============================================================
import logging
from typing import Any, Dict


class SessionAI:
    """
    Handles session ID generation for conversations, used for context/memory.
    """

    @staticmethod
    def get_session_id(msg: Dict[str, Any]) -> str:
        """
        Returns a structured, stable session ID for Zulip messages.

        Formats:
        - Private: "<private>id1-id2-id3" (sorted user IDs)
        - Stream:  "<stream>stream_name:<topic>topic_name"

        Design notes:
        - No character replacements (Zulip allows colons/Unicode)
        - Avoids using sender email (unstable for privacy/consistency)
        - Structured tokens help easy reverse parsing and debugging
        """
        if msg["type"] == "private":
            recipient_ids = sorted(user["id"] for user in msg["display_recipient"])
            session_id = f"<private>{'-'.join(map(str, recipient_ids))}</private>"
        else:
            stream_name = msg["display_recipient"]  # Always a string in stream messages
            topic = msg["subject"]  # Fallback still good
            session_id = f"<stream>{stream_name}</stream>::<topic>{topic}</topic>"

        logging.info("Generated session_id: %s", session_id)
        return session_id
