# ===============================================================
#  Created by:   RIADVICE SUARL
#  Author:       Ghazi Triki
#  Contact:      devops@riadvice.tn
#  Copyright:    2025 RIADVICE SUARL (c)
#  All rights reserved. You may not use, distribute, or modify
#  this code in source or binary form without the express
#  written permission of RIADVICE SUARL.
# ===============================================================
"""Database utility functions."""

import logging
from typing import Any, Dict, Optional
from urllib.parse import quote_plus

from django.conf import settings

logger = logging.getLogger(__name__)


class DatabaseUtils:
    @staticmethod
    def get_sqlalchemy_connection_string(database: Optional[Dict[str, Any]] = None) -> str:
        """Generates a SQLAlchemy connection string for PostgreSQL."""
        db_settings = database or settings.DATABASES.get("default", {})

        try:
            user = db_settings["USER"]
            password = db_settings["PASSWORD"] or ""
            host = db_settings.get("HOST", "localhost")
            port = db_settings.get("PORT", "5432")
            name = db_settings["NAME"]

            # Construct the connection string
            conn_str = f"postgresql://{quote_plus(user)}:{quote_plus(password)}@{host}:{port}/{name}"
            logger.info("Generated SQLAlchemy connection string")
            return conn_str

        except KeyError as e:
            logger.error(f"Missing required database setting: {e}")
            raise ValueError(f"Missing database setting: {e}")
        except Exception as e:
            logger.error(f"Failed to generate connection string: {str(e)}")
            raise
