import sqlite3
from datetime import date

# Connect to database
conn = sqlite3.connect("library_db.sqlite")
cur = conn.cursor()

# 1️⃣ Add a sample book
cur.execute("INSERT INTO books (title, author, year) VALUES (?, ?, ?)",
            ("Harry Potter", "J.K. Rowling", 1997))

# 2️⃣ Add a sample member
cur.execute("INSERT INTO members (name, email, phone) VALUES (?, ?, ?)",
            ("John Doe", "john@example.com", "1234567890"))

# 3️⃣ Borrow the book
cur.execute("INSERT INTO borrowed (book_id, member_id, borrow_date) VALUES (?, ?, ?)",
            (1, 1, date.today().isoformat()))

# 4️⃣ Update book availability
cur.execute("UPDATE books SET available = 0 WHERE id = 1")

# 5️⃣ Fetch all books
cur.execute("SELECT * FROM books")
print("Books:", cur.fetchall())

# 6️⃣ Fetch borrowed books with member names
cur.execute("""
SELECT b.title, m.name, br.borrow_date
FROM borrowed br
JOIN books b ON br.book_id = b.id
JOIN members m ON br.member_id = m.id
""")
print("Borrowed Books:", cur.fetchall())

conn.commit()
conn.close()
