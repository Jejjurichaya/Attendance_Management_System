import sqlite3

# Connect (or create) database
conn = sqlite3.connect('attendance.db')
c = conn.cursor()

# Create students table
c.execute('''
CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL
)
''')

# Create attendance table
c.execute('''
CREATE TABLE IF NOT EXISTS attendance (
    id INTEGER,
    date TEXT,
    time TEXT,
    FOREIGN KEY (id) REFERENCES students(id)
)
''')

conn.commit()
conn.close()

print("Database created successfully!")
