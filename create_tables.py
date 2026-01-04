import sqlite3

# Connect to (or create) the database
conn = sqlite3.connect("library_db.sqlite")
cur = conn.cursor()

# ------------------ Books Table ------------------
cur.execute("""
CREATE TABLE IF NOT EXISTS books (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    author TEXT,
    year INTEGER,
    genre TEXT,
    language TEXT,
    nationality TEXT,
    publisher TEXT,
    age_group TEXT,
    format TEXT,
    available INTEGER DEFAULT 1
)
""")

# ------------------ Members Table ------------------
cur.execute("""
CREATE TABLE IF NOT EXISTS members (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT,
    phone TEXT
)
""")

# ------------------ Borrowed Table ------------------
cur.execute("""
CREATE TABLE IF NOT EXISTS borrowed (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    member_id INTEGER NOT NULL,
    book_id INTEGER NOT NULL,
    borrow_date TEXT,
    return_date TEXT,
    FOREIGN KEY (member_id) REFERENCES members(id),
    FOREIGN KEY (book_id) REFERENCES books(id)
)
""")

conn.commit()
conn.close()

print("✅ All tables created successfully!")
