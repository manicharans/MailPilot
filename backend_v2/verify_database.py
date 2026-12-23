
import sqlite3

conn = sqlite3.connect("mailpilot.db")

print("EMAIL COLUMNS:")
for row in conn.execute("PRAGMA table_info(emails)"):
    print(row[1])

print("\nTASK COLUMNS:")
for row in conn.execute("PRAGMA table_info(tasks)"):
    print(row[1])

print("\nTOTAL EMAILS:")
print(conn.execute("SELECT COUNT(*) FROM emails").fetchone()[0])

print("\nTOTAL TASKS:")
print(conn.execute("SELECT COUNT(*) FROM tasks").fetchone()[0])

print("\nTASK TYPE COUNTS:")
for row in conn.execute(
    "SELECT task_type, COUNT(*) FROM tasks GROUP BY task_type"
):
    print(row)

print("\nDATABASE INTEGRITY:")
print(conn.execute("PRAGMA integrity_check").fetchone()[0])

conn.close()
