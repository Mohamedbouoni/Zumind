# ===============================================================
#  Created by:   RIADVICE SUARL
#  Author:       Ghazi Triki
#  Contact:      devops@riadvice.tn
#  Copyright:    2025 RIADVICE SUARL (c)
#  All rights reserved. You may not use, distribute, or modify
#  this code in source or binary form without the express
#  written permission of RIADVICE SUARL.
# ===============================================================
import os
import sqlite3
import logging
from typing import Tuple, Optional, List, Dict


class BotDB:
    """
    Manages the SQLite database for contexts, user settings, and other bot data.
    """

    def __init__(self, db_name: str = "zulip_ovhai.db", data_folder: str = "data"):
        self.logger = logging.getLogger("db.BotDB")
        self.logger.info(f"Initializing DB at {os.path.join(data_folder, db_name)}")

        if not os.path.exists(data_folder):
            os.makedirs(data_folder)
            self.logger.info(f"Created data folder: {data_folder}")
        self.db_file = os.path.join(data_folder, db_name)
        if os.path.isfile(db_name) and not os.path.isfile(self.db_file):
            os.rename(db_name, self.db_file)
            self.logger.info(f"Migrated database to {self.db_file}")
        self.sqlite_url = f"sqlite:///{self.db_file}"
        self.conn = sqlite3.connect(self.db_file)
        self.cur = self.conn.cursor()

        self.logger.info("Creating tables if they do not exist.")
        self.cur.execute("""
            CREATE TABLE IF NOT EXISTS contexts(
                name TEXT PRIMARY KEY,
                value TEXT
            )
        """)
        self.cur.execute("""
            CREATE TABLE IF NOT EXISTS user_settings(
                key TEXT PRIMARY KEY,
                value TEXT
            )
        """)
        self.conn.commit()
        self.logger.info("DB initialized.")

    # --- Contexts (existing) ---
    def delete_context(self, context_name: str):
        self.logger.info(f"Deleting context: {context_name}")
        self.cur.execute("DELETE FROM contexts WHERE name = ?", (context_name,))
        self.conn.commit()
        self.refetch_contexts()

    def refetch_contexts(self) -> List[Tuple[str, str]]:
        self.logger.info("Fetching all contexts.")
        self.cur.execute("SELECT * FROM contexts")
        results = self.cur.fetchall()
        self.logger.debug(f"Fetched contexts: {results}")
        return results

    def upsert_context(self, context_name: str, context_value: str):
        self.logger.info(f"Upserting context: {context_name}")
        context_exists = self.cur.execute(
            "SELECT * FROM contexts WHERE name = ?", (context_name,)
        ).fetchone()
        if context_exists:
            self.logger.debug(f"Updating existing context: {context_name}")
            self.cur.execute(
                "UPDATE contexts SET value = ? WHERE name = ?",
                (context_value, context_name),
            )
        else:
            self.logger.debug(f"Inserting new context: {context_name}")
            self.cur.execute(
                "INSERT INTO contexts (name, value) VALUES (?, ?)",
                (context_name, context_value),
            )
        self.conn.commit()
        self.refetch_contexts()

    # --- User/global settings for provider/model selection ---
    def set_user_setting(self, key: str, value: str):
        self.logger.info(f"Setting user/global setting: {key} = {value}")
        existing = self.cur.execute(
            "SELECT * FROM user_settings WHERE key = ?", (key,)
        ).fetchone()
        if existing:
            self.cur.execute(
                "UPDATE user_settings SET value = ? WHERE key = ?",
                (value, key)
            )
        else:
            self.cur.execute(
                "INSERT INTO user_settings (key, value) VALUES (?, ?)",
                (key, value)
            )
        self.conn.commit()

    def get_user_setting(self, key: str) -> Optional[str]:
        self.logger.info(f"Getting user/global setting for key: {key}")
        row = self.cur.execute(
            "SELECT value FROM user_settings WHERE key = ?", (key,)
        ).fetchone()
        result = row[0] if row else None
        self.logger.debug(f"Setting value: {result}")
        return result

    def get_all_user_settings(self) -> Dict[str, str]:
        self.logger.info("Getting all user/global settings.")
        self.cur.execute("SELECT key, value FROM user_settings")
        result = {row[0]: row[1] for row in self.cur.fetchall()}
        self.logger.debug(f"All settings: {result}")
        return result
