import os
import sqlite3

def setup_db(db_name="zulip_ovhai.db", data_folder="data"):
    """
    Ensures the data directory and database file are present.
    Moves db file to the data directory if necessary.
    Returns (db_file_path, sqlite_url, connection, cursor)
    """
    # Ensure the data directory exists
    if not os.path.exists(data_folder):
        os.makedirs(data_folder)

    db_file = os.path.join(data_folder, db_name)

    # If the db is present in cwd, move it to the data folder
    if os.path.isfile(db_name) and not os.path.isfile(db_file):
        os.rename(db_name, db_file)

    sqlite_url = f"sqlite:///{db_file}"

    # Connect to SQLite DB
    conn = sqlite3.connect(db_file)
    cur = conn.cursor()

    cur.execute(
        "CREATE TABLE IF NOT EXISTS contexts(name TEXT PRIMARY KEY, value TEXT)"
    )

    return db_file, sqlite_url, conn, cur

def delete_context(context_name, conn, cur):
    cur.execute("DELETE FROM contexts WHERE name = ?", (context_name,))
    conn.commit()
    refetch_contexts(cur)

def refetch_contexts(cur):
    global contexts
    contexts = cur.execute("SELECT * FROM contexts").fetchall()

def upsert_context(context_name, context_value, conn, cur):
    context_exists = cur.execute(
        "SELECT * FROM contexts WHERE name = ?", (context_name,)
    ).fetchone()
    if context_exists:
        cur.execute(
            "UPDATE contexts SET value = ? WHERE name = ?",
            (context_value, context_name),
        )
    else:
        cur.execute(
            "INSERT INTO contexts (name, value) VALUES (?, ?)",
            (context_name, context_value),
        )
    conn.commit()
    refetch_contexts(cur)