import sqlite3

con = sqlite3.connect("instance/app.db")

print("USERS")
for row in con.execute("SELECT id, email FROM users"):
    print(row)

print("STUDENTS")
for row in con.execute("SELECT id, full_name, email FROM students"):
    print(row)

con.close()