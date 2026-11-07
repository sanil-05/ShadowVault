# ---------------------------------------------------------
#  shadowvault_db.py
#  SQLite helper for the ShadowVault project
# ---------------------------------------------------------
import sqlite3
from datetime import datetime
from pathlib import Path
import socket
import tkinter.messagebox as msg


DB_PATH = Path("shadowvault.db")
MAX_USERS = 5


# ---------- internal util --------------------------------
def _connect():
    return sqlite3.connect(DB_PATH)


# ---------- schema + first‑run init ----------------------
def init_db():
    """Create tables (if missing) and insert an 'app_start' event."""
    with _connect() as conn:
        c = conn.cursor()

        # 1) Users table
        c.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT,
                email TEXT,
                dob TEXT,
                ip TEXT,
                face_id TEXT,
                registered DATETIME
            )
        """)

        # 2) All access log (granted + denied)
        c.execute("""
            CREATE TABLE IF NOT EXISTS log_access (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                name TEXT,
                access TEXT,      -- 'granted' | 'denied'
                ip TEXT,
                details TEXT,
                timestamp DATETIME
            )
        """)

        # 3) Registration events
        c.execute("""
            CREATE TABLE IF NOT EXISTS log_registration (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                ip TEXT,
                timestamp DATETIME
            )
        """)

        # first‑boot marker (optional)
        c.execute("INSERT INTO log_access (access, timestamp, details) VALUES (?, ?, ?)",
                  ("app_start", datetime.now(), "Application launched"))
        conn.commit()


# ---------- user helpers ---------------------------------
def user_count() -> int:
    with _connect() as conn:
        c = conn.cursor()
        c.execute("SELECT COUNT(*) FROM users")
        return c.fetchone()[0]


def add_user(name, email, dob, ip=None):
    """Register a new user (if under limit). Returns new user_id or None if blocked."""
    if user_count() >= MAX_USERS:
        msg.showerror("Limit Reached", "User limit exceeded. Cannot register more users.")
        return None
        
    ip = ip or _local_ip()
    now = datetime.now()

    with _connect() as conn:
        c = conn.cursor()
        c.execute("""
            INSERT INTO users (name, email, dob, ip, registered)
            VALUES (?, ?, ?, ?, ?)
        """, (name, email, dob, ip,  now))
        user_id = c.lastrowid

        # log registration event
        c.execute("""
            INSERT INTO log_registration (user_id, ip, timestamp)
            VALUES (?, ?, ?)
        """, (user_id, ip, now))

        conn.commit()
        return user_id


def get_user_by_face(face_id):
    """Return (id, name) if face recognised, else (None, None)."""
    with _connect() as conn:
        c = conn.cursor()
        c.execute("SELECT id, name FROM users WHERE face_id = ?", (face_id,))
        row = c.fetchone()
        return row if row else (None, None)


# ---------- access logging -------------------------------
def log_access(user_id, name, access: str, details="", ip=None):
    """
    Log any access attempt.
    access: 'granted' | 'denied'
    user_id, name can be None for denied/unknown.
    """
    ip = ip or _local_ip()
    with _connect() as conn:
        c = conn.cursor()
        c.execute("""
            INSERT INTO log_access (user_id, name, access, ip, details, timestamp)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (user_id, name, access, ip, details, datetime.now()))
        conn.commit()


# ---------- first‑time helper -----------------------------
def is_first_time_run() -> bool:
    """True if there are zero registered users."""
    return user_count() == 0


# ---------- misc -----------------------------------------
def _local_ip():
    try:
        return socket.gethostbyname(socket.gethostname())
    except Exception:
        return "0.0.0.0"


# ---------------------------------------------------------
#  Quick self‑test (run this file standalone)
# ---------------------------------------------------------
if __name__ == "__main__":
    init_db()
    print("Current user count:", user_count())

    if is_first_time_run():
        print("No users yet — registering demo user...")
        uid = add_user("Alice", "alice@example.com", "1990-01-01", "alice_face.png")
        print("Registered UID:", uid)

    # Simulate login success
    uid, name = get_user_by_face("alice_face.png")
    log_access(uid, name, "granted", details="Face matched with high confidence")

    # Simulate failed attempt
    log_access(None, None, "denied", details="Unknown face")

    print("DB ready → open shadowvault.db with DB Browser to inspect tables.")
