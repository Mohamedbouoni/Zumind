import os
import sqlite3
from typing import Tuple, Optional, List, Dict

class BotDB:
    """
    Manages the SQLite database for contexts, user settings, and other bot data.
    """
    def __init__(self, db_name: str = "zulip_ovhai.db", data_folder: str = "data"):
        # Ensure data directory exists
        if not os.path.exists(data_folder):
            os.makedirs(data_folder)
        self.db_file = os.path.join(data_folder, db_name)
        # Migrate old DB if needed
        if os.path.isfile(db_name) and not os.path.isfile(self.db_file):
            os.rename(db_name, self.db_file)
        self.sqlite_url = f"sqlite:///{self.db_file}"
        self.conn = sqlite3.connect(self.db_file)
        self.cur = self.conn.cursor()
        # Table for chatbot contexts
        self.cur.execute("""
            CREATE TABLE IF NOT EXISTS contexts(
                name TEXT PRIMARY KEY,
                value TEXT
            )
        """)
        # Table for user/global settings (provider, model, etc.)
        self.cur.execute("""
            CREATE TABLE IF NOT EXISTS user_settings(
                key TEXT PRIMARY KEY,
                value TEXT
            )
        """)
        self.conn.commit()

    # --- Contexts (existing) ---
    def delete_context(self, context_name: str):
        """Delete a context by name."""
        self.cur.execute("DELETE FROM contexts WHERE name = ?", (context_name,))
        self.conn.commit()
        self.refetch_contexts()

    def refetch_contexts(self) -> List[Tuple[str, str]]:
        """Fetch all contexts as (name, value) pairs."""
        self.cur.execute("SELECT * FROM contexts")
        return self.cur.fetchall()

    def upsert_context(self, context_name: str, context_value: str):
        """Insert or update a context."""
        context_exists = self.cur.execute(
            "SELECT * FROM contexts WHERE name = ?", (context_name,)
        ).fetchone()
        if context_exists:
            self.cur.execute(
                "UPDATE contexts SET value = ? WHERE name = ?",
                (context_value, context_name),
            )
        else:
            self.cur.execute(
                "INSERT INTO contexts (name, value) VALUES (?, ?)",
                (context_name, context_value),
            )
        self.conn.commit()
        self.refetch_contexts()

    # --- User/global settings for provider/model selection ---
    def set_user_setting(self, key: str, value: str):
        """Set or update a user/global setting."""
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
        """Get a user/global setting by key."""
        row = self.cur.execute(
            "SELECT value FROM user_settings WHERE key = ?", (key,)
        ).fetchone()
        return row[0] if row else None

    def get_all_user_settings(self) -> Dict[str, str]:
        """Return all settings as a dictionary."""
        self.cur.execute("SELECT key, value FROM user_settings")
        return {row[0]: row[1] for row in self.cur.fetchall()}
