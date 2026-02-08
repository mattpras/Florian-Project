import sqlite3

conn = sqlite3.connect("gazettes.db")
cur = conn.cursor()

cur.execute("""
CREATE TABLE IF NOT EXISTS pages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    gazette_id TEXT,
    year INTEGER,
    issue INTEGER,
    page INTEGER,
    text TEXT,
    source_pdf TEXT
);
""")

conn.commit()
conn.close()

print("Database created.")