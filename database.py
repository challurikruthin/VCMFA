import sqlite3
import hashlib
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "users.db")

def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            username      TEXT    UNIQUE NOT NULL,
            password_hash TEXT    NOT NULL,
            share1_path   TEXT    NOT NULL,
            share2_hash   TEXT    NOT NULL,
            failed_attempts INTEGER DEFAULT 0,
            locked          INTEGER DEFAULT 0,
            last_login      TEXT    DEFAULT NULL,
            created_at      TEXT    DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS login_history (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            username   TEXT NOT NULL,
            status     TEXT NOT NULL,
            reason     TEXT,
            timestamp  TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()

def hash_password(password):
    salt = "vcmfa_salt_2024"
    return hashlib.sha256((password + salt).encode()).hexdigest()

def create_user(username, password, share1_path, share2_hash):
    try:
        conn = sqlite3.connect(DB_PATH)
        conn.execute(
            "INSERT INTO users (username, password_hash, share1_path, share2_hash) VALUES (?,?,?,?)",
            (username, hash_password(password), share1_path, share2_hash)
        )
        conn.commit()
        conn.close()
        return True
    except sqlite3.IntegrityError:
        return False

def get_user(username):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    row = conn.execute("SELECT * FROM users WHERE username=?", (username,)).fetchone()
    conn.close()
    return dict(row) if row else None

def check_password(username, password):
    user = get_user(username)
    if not user:
        return False
    return user["password_hash"] == hash_password(password)

def increment_failed_attempts(username):
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        UPDATE users SET failed_attempts = failed_attempts + 1
        WHERE username = ?
    """, (username,))
    user = conn.execute("SELECT failed_attempts FROM users WHERE username=?", (username,)).fetchone()
    if user and user[0] >= 3:
        conn.execute("UPDATE users SET locked = 1 WHERE username = ?", (username,))
    conn.commit()
    conn.close()

def reset_failed_attempts(username):
    conn = sqlite3.connect(DB_PATH)
    conn.execute("UPDATE users SET failed_attempts = 0, locked = 0 WHERE username = ?", (username,))
    conn.commit()
    conn.close()

def update_last_login(username):
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    conn = sqlite3.connect(DB_PATH)
    conn.execute("UPDATE users SET last_login = ? WHERE username = ?", (now, username))
    conn.commit()
    conn.close()

def add_login_history(username, status, reason=None):
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        "INSERT INTO login_history (username, status, reason) VALUES (?,?,?)",
        (username, status, reason)
    )
    conn.commit()
    conn.close()

def get_login_history(username, limit=5):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    rows = conn.execute("""
        SELECT * FROM login_history
        WHERE username = ?
        ORDER BY timestamp DESC LIMIT ?
    """, (username, limit)).fetchall()
    conn.close()
    return [dict(r) for r in rows]