
import sqlite3

DATABASE = "mailpilot.db"

conn = sqlite3.connect(DATABASE)

try:
    conn.execute(
        "ALTER TABLE emails ADD COLUMN context JSON"
    )

    conn.execute("""
        ALTER TABLE tasks
        ADD COLUMN task_type VARCHAR NOT NULL DEFAULT 'Other'
    """)

    conn.execute(
        "ALTER TABLE tasks ADD COLUMN organization VARCHAR"
    )

    conn.execute(
        "ALTER TABLE tasks ADD COLUMN opportunity VARCHAR"
    )

    conn.execute(
        "ALTER TABLE tasks ADD COLUMN context_type VARCHAR"
    )

    conn.commit()

    print("Database migration completed successfully")

except Exception as error:
    conn.rollback()
    print("Migration failed:", error)

finally:
    conn.close()
