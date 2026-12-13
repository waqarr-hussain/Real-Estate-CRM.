from sqlalchemy import text
from app.database import engine

with engine.connect() as conn:
    rows = conn.execute(
        text("""
            SELECT
                conname,
                pg_get_constraintdef(oid) AS definition
            FROM pg_constraint
            WHERE conrelid = to_regclass('leads')
            AND contype = 'c'
        """)
    ).fetchall()

    print("\n========== LEADS CHECK CONSTRAINTS ==========")

    for row in rows:
        print(row)

    print("=============================================")
