# ===============================================================
#  Created by:   RIADVICE SUARL
#  Author:       Ghazi Triki
#  Contact:      devops@riadvice.tn
#  Copyright:    2025 RIADVICE SUARL (c)
#  All rights reserved. You may not use, distribute, or modify
#  this code in source or binary form without the express
#  written permission of RIADVICE SUARL.
# ===============================================================
from botserver.lib.commands.base import ZulipAICommand
from botserver.lib.session_ai import SessionAI
from botserver.models.constants import ConfigKey, ConfigScope


class AISetCommand(ZulipAICommand):
    command_name = "set"

    def handle(self, msg, subcommands, content, session_ai: SessionAI):
        self.logger.info("/ai set command invoked: %s", content)

        if not content or "=" not in content:
            self.send_reply(session_ai=session_ai, response="❌ Invalid syntax. Use `/ai set [scope:]key=value`")
            return

        try:
            raw_key, raw_value = content.strip().split("=", 1)
        except ValueError:
            self.send_reply(session_ai=session_ai, response="❌ Could not parse `key=value` format.")
            return

        # Scope detection
        if ":" in raw_key:
            scope, key = raw_key.split(":", 1)
            scope = scope.strip().lower()
        else:
            # Not really used later
            scope = "session"
            key = raw_key

        key = key.strip().lower()
        value = raw_value.strip()

        # Supported keys and types
        valid_keys = {
            "temperature": float,
            "max_tokens" : int,
            "model"      : str,
            "provider"   : str,
        }

        if key not in valid_keys:
            self.send_reply(session_ai=session_ai, response=f"❌ Unknown config key: `{key}`")
            return

        try:
            parsed_value = valid_keys[key](value)
        except ValueError:
            self.send_reply(session_ai=session_ai,
                            response=f"❌ Invalid value for `{key}`. Expected `{valid_keys[key].__name__}`.")
            return

        # Scope application
        if scope == "app":
            context_scope = ConfigScope.APP.value
        else:
            context_scope = session_ai.get_session_id()  # default to session scope

        # Enum check
        config_key_enum = getattr(ConfigKey, key.upper(), None)
        if not config_key_enum:
            self.send_reply(session_ai=session_ai, response=f"❌ Internal error: no ConfigKey enum for `{key}`.")
            return

        session_ai.context.set_context_config(
            key=config_key_enum,
            raw_value=parsed_value,
            scope=context_scope
        )

        self.send_reply(
            session_ai=session_ai,
            response=f"✅ `{key}` set to `{parsed_value}` in `{scope}` scope."
        )
