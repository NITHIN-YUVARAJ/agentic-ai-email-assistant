import sqlite3

connection = sqlite3.connect("emails.db")
cursor = connection.cursor()


# -------------------------
# USERS TABLE
# -------------------------

cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL
)
""")


# -------------------------
# CONTACTS TABLE
# -------------------------

cursor.execute("""
CREATE TABLE IF NOT EXISTS contacts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL
)
""")


# -------------------------
# EMAILS TABLE
# -------------------------

cursor.execute("""
CREATE TABLE IF NOT EXISTS emails (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    sender_id INTEGER NOT NULL,
    recipient_id INTEGER NOT NULL,
    subject TEXT NOT NULL,
    body TEXT NOT NULL,
    timestamp TEXT NOT NULL,
    is_read INTEGER DEFAULT 0,
    is_starred INTEGER DEFAULT 0,

    FOREIGN KEY (sender_id) REFERENCES contacts(id),
    FOREIGN KEY (recipient_id) REFERENCES users(id)
)
""")


# -------------------------
# DRAFTS TABLE
# -------------------------

cursor.execute("""
CREATE TABLE IF NOT EXISTS drafts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    recipient_email TEXT NOT NULL,
    subject TEXT,
    body TEXT NOT NULL,
    created_at TEXT NOT NULL,
    status TEXT DEFAULT 'draft'
)
""")


connection.commit()
connection.close()

print("Stage 2 database created successfully!")