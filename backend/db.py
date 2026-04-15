import sqlite3


DB_PATH = "chat_history.db"

def init_db():
    print("Initializing database...")
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    c.execute("""
    CREATE TABLE IF NOT EXISTS chats (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        role TEXT,
        message TEXT
    )
    """)

    conn.commit()
    conn.close()


def save_message(role, message):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    c.execute(
        "INSERT INTO chats (role, message) VALUES (?, ?)",
        (role, message)
    )

    conn.commit()
    conn.close()


def load_chat_history():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    c.execute("SELECT role, message FROM chats")
    rows = c.fetchall()

    conn.close()
    return rows