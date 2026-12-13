
from sqlalchemy import text
from app.database import engine


query = text("""
    SELECT
        tc.table_name,
        kcu.column_name,
        ccu.table_name AS foreign_table,
        ccu.column_name AS foreign_column,
        rc.delete_rule,
        rc.update_rule
    FROM information_schema.table_constraints AS tc
    JOIN information_schema.key_column_usage AS kcu
        ON tc.constraint_name = kcu.constraint_name
        AND tc.constraint_schema = kcu.constraint_schema
    JOIN information_schema.constraint_column_usage AS ccu
        ON ccu.constraint_name = tc.constraint_name
        AND ccu.constraint_schema = tc.constraint_schema
    JOIN information_schema.referential_constraints AS rc
        ON rc.constraint_name = tc.constraint_name
        AND rc.constraint_schema = tc.constraint_schema
    WHERE tc.constraint_type = 'FOREIGN KEY'
      AND tc.table_schema = 'public'
      AND tc.table_name IN (
          'customers',
          'leads',
          'properties'
      )
    ORDER BY tc.table_name;
""")


def check_foreign_keys():

    print("\n========== FOREIGN KEY AUDIT ==========\n")

    with engine.connect() as connection:

        results = connection.execute(query).fetchall()

        if not results:
            print("No foreign keys found.")

        else:
            for row in results:
                print(f"Table: {row.table_name}")
                print(f"Column: {row.column_name}")
                print(f"References: {row.foreign_table}.{row.foreign_column}")
                print(f"ON DELETE: {row.delete_rule}")
                print(f"ON UPDATE: {row.update_rule}")
                print("-" * 50)

    engine.dispose()


if __name__ == "__main__":
    check_foreign_keys()
