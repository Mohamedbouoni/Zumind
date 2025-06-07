import os
import sqlite3
from typing import Tuple, Optional, List

class BotDB:
    """
    Manages the SQLite database for contexts and other bot data.
    """
    def __init__(self, db_name: str = "zulip_ovhai.db", data_folder: str = "data"):
        if not os.path.exists(data_folder):
            os.makedirs(data_folder)
        self.db_file = os.path.join(data_folder, db_name)
        if os.path.isfile(db_name) and not os.path.isfile(self.db_file):
            os.rename(db_name, self.db_file)
        self.sqlite_url = f"sqlite:///{self.db_file}"
        self.conn = sqlite3.connect(self.db_file)
        self.cur = self.conn.cursor()
        self.cur.execute("CREATE TABLE IF NOT EXISTS contexts(name TEXT PRIMARY KEY, value TEXT)")
        self.conn.commit()

    def delete_context(self, context_name: str):
        self.cur.execute("DELETE FROM contexts WHERE name = ?", (context_name,))
        self.conn.commit()
        self.refetch_contexts()

    def refetch_contexts(self) -> List[Tuple[str, str]]:
        self.cur.execute("SELECT * FROM contexts")
        return self.cur.fetchall()

    def upsert_context(self, context_name: str, context_value: str):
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
