
from sqlalchemy import text

from app.database import engine


def check_constraints():

    query = text("""
        SELECT
            tc.table_name,
            tc.constraint_name,
            tc.constraint_type,
            kcu.column_name,
            ccu.table_name AS foreign_table,
            ccu.column_name AS foreign_column,
            cc.check_clause

        FROM information_schema.table_constraints AS tc

        LEFT JOIN information_schema.key_column_usage AS kcu
            ON tc.constraint_name = kcu.constraint_name
            AND tc.table_schema = kcu.table_schema
            AND tc.table_name = kcu.table_name

        LEFT JOIN information_schema.constraint_column_usage AS ccu
            ON tc.constraint_name = ccu.constraint_name
            AND tc.table_schema = ccu.table_schema

        LEFT JOIN information_schema.check_constraints AS cc
            ON tc.constraint_name = cc.constraint_name
            AND tc.constraint_schema = cc.constraint_schema

        WHERE tc.table_schema = 'public'
          AND tc.table_name IN (
              'agents',
              'customers',
              'leads',
              'properties'
          )

        ORDER BY
            tc.table_name,
            tc.constraint_type,
            tc.constraint_name;
    """)

    with engine.connect() as connection:

        results = connection.execute(query).mappings().all()

        print("\n========== DATABASE CONSTRAINT AUDIT ==========\n")

        if not results:
            print("No constraints found!")
            return

        for row in results:

            print(f"Table           : {row['table_name']}")
            print(f"Constraint Name : {row['constraint_name']}")
            print(f"Constraint Type : {row['constraint_type']}")
            print(f"Column          : {row['column_name']}")

            if row["foreign_table"]:
                print(f"Foreign Table   : {row['foreign_table']}")
                print(f"Foreign Column  : {row['foreign_column']}")

            if row["check_clause"]:
                print(f"Check Condition : {row['check_clause']}")

            print("-" * 55)

        print("\n========== AUDIT COMPLETED ==========\n")


if __name__ == "__main__":
    check_constraints()
