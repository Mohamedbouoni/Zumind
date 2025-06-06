# utils/db.py

import os
import sqlite3

class BotDB:
    def __init__(self, db_name="zulip_ovhai.db", data_folder="data"):
        # Ensure the data directory exists
        if not os.path.exists(data_folder):
            os.makedirs(data_folder)

        self.db_file = os.path.join(data_folder, db_name)
        # If the db is present in cwd, move it to the data folder
        if os.path.isfile(db_name) and not os.path.isfile(self.db_file):
            os.rename(db_name, self.db_file)

        self.sqlite_url = f"sqlite:///{self.db_file}"
        self.conn = sqlite3.connect(self.db_file, check_same_thread=False)
        self.cur = self.conn.cursor()
        self._init_tables()
        self.contexts = self.refetch_contexts()

    def _init_tables(self):
        self.cur.execute(
            "CREATE TABLE IF NOT EXISTS contexts(name TEXT PRIMARY KEY, value TEXT)"
        )
        self.conn.commit()

    def upsert_context(self, context_name, context_value):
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
        self.contexts = self.refetch_contexts()

    def delete_context(self, context_name):
        self.cur.execute("DELETE FROM contexts WHERE name = ?", (context_name,))
        self.conn.commit()
        self.contexts = self.refetch_contexts()

    def refetch_contexts(self):
        self.cur.execute("SELECT * FROM contexts")
        return self.cur.fetchall()

    def get_contexts(self):
        return self.contexts

    def close(self):
        self.conn.close()
