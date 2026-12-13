
from sqlalchemy import text
from app.database import engine


query = text("""
    SELECT
        conrelid::regclass AS table_name,
        conname AS constraint_name,
        pg_get_constraintdef(oid) AS definition
    FROM pg_constraint
    WHERE contype = 'c'
      AND connamespace = 'public'::regnamespace
      AND conrelid::regclass::text IN ('properties', 'leads')
    ORDER BY table_name, constraint_name;
""")


def check_business_constraints():

    print("\n========== BUSINESS CHECK CONSTRAINT AUDIT ==========\n")

    with engine.connect() as connection:

        results = connection.execute(query).fetchall()

        if not results:
            print("No CHECK constraints found.")

        else:
            for row in results:
                print(f"Table: {row.table_name}")
                print(f"Constraint: {row.constraint_name}")
                print(f"Definition: {row.definition}")
                print("-" * 50)

    print("\n========== AUDIT COMPLETED ==========\n")


if __name__ == "__main__":
    check_business_constraints()
