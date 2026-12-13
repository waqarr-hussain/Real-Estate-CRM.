
from sqlalchemy import text

from app.database import engine


TABLES = [
    "agents",
    "customers",
    "leads",
    "properties",
]


def check_table_counts():

    print("\n========== DATABASE RECORD AUDIT ==========")

    with engine.connect() as connection:

        database = connection.execute(
            text("SELECT current_database()")
        ).scalar()

        print(f"\nConnected Database: {database}")

        print("\n========== TABLE COUNTS ==========")

        for table in TABLES:

            query = text(
                f"SELECT COUNT(*) FROM {table}"
            )

            count = connection.execute(query).scalar()

            print(f"{table}: {count} records")

        print("\n========== ALEMBIC VERSION ==========")

        version = connection.execute(
            text("""
                SELECT version_num
                FROM alembic_version
            """)
        ).scalar()

        print(f"Current Migration: {version}")

    print("\n========== AUDIT COMPLETED ==========")


if __name__ == "__main__":
    check_table_counts()
