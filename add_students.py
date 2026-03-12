import sqlite3

conn = sqlite3.connect("database.db")
cursor = conn.cursor()

students = [
    ("Alice",),
    ("Bob",),
    ("Charlie",),
    ("David",),
    ("Emma",)
]

cursor.executemany("INSERT INTO students(name) VALUES(?)", students)

conn.commit()
conn.close()

print("Students added successfully!")