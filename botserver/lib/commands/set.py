# ===============================================================
#  Created by:   RIADVICE SUARL
#  Author:       Ghazi Triki
#  Contact:      devops@riadvice.tn
#  Copyright:    2025 RIADVICE SUARL (c)
#  All rights reserved. You may not use, distribute, or modify
#  this code in source or binary form without the express
#  written permission of RIADVICE SUARL.
# ===============================================================
from django.utils.translation import gettext as _
from botserver.lib.commands.base import ZulipAICommand
from botserver.lib.session_ai import SessionAI
from botserver.models.constants import ConfigKey, ConfigScope


class AISetCommand(ZulipAICommand):
    command_name = "set"

    def handle(self, msg, subcommands, content, session_ai: SessionAI):
        self.logger.info(f"/ai set command invoked: {content}")

        if not content or "=" not in content:
            self.send_reply(session_ai=session_ai, response=_("❌ Invalid syntax. Use `/ai set [scope:]key=value`"))
            return

        try:
            raw_key, raw_value = content.strip().split("=", 1)
        except ValueError:
            self.send_reply(session_ai=session_ai, response=_("❌ Could not parse `key=value` format."))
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
            self.send_reply(session_ai=session_ai, response=_("❌ Unknown config key: `{key}`").format(key=key))
            return

        try:
            parsed_value = valid_keys[key](value)
        except ValueError:
            self.send_reply(session_ai=session_ai,
                            response=_("❌ Invalid value for `{key}`. Expected `{expected_type}`.").format(
                                key=key,
                                expected_type=valid_keys[key].__name__
                            ))
            return

        # Scope application
        if scope == "app":
            context_scope = ConfigScope.APP.value
        else:
            context_scope = session_ai.get_session_id()  # default to session scope

        # Enum check
        config_key_enum = getattr(ConfigKey, key.upper(), None)
        if not config_key_enum:
            self.send_reply(session_ai=session_ai,
                            response=_("❌ Internal error: no ConfigKey enum for `{key}`.").format(key=key))
            return

        session_ai.context.set_context_config(
            key=config_key_enum,
            raw_value=parsed_value,
            scope=context_scope
        )

        self.send_reply(
            session_ai=session_ai,
            response=_("✅ `{key}` set to `{value}` in `{scope}` scope.").format(
                key=key,
                value=parsed_value,
                scope=scope
            )
        )
