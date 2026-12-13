
from sqlalchemy import text

from app.database import engine


def check_unique_indexes():

    query = text("""
        SELECT
            schemaname,
            tablename,
            indexname,
            indexdef

        FROM pg_indexes

        WHERE schemaname = 'public'
          AND tablename IN (
              'agents',
              'customers',
              'leads',
              'properties'
          )
          AND indexdef ILIKE '%UNIQUE%'

        ORDER BY
            tablename,
            indexname;
    """)

    with engine.connect() as connection:

        results = connection.execute(query).mappings().all()

        print("\n========== UNIQUE INDEX AUDIT ==========\n")

        if not results:
            print("No unique indexes found!")
            return

        for row in results:

            print(f"Schema     : {row['schemaname']}")
            print(f"Table      : {row['tablename']}")
            print(f"Index Name : {row['indexname']}")
            print(f"Definition : {row['indexdef']}")

            print("-" * 60)

        print("\n========== AUDIT COMPLETED ==========\n")


if __name__ == "__main__":
    check_unique_indexes()
