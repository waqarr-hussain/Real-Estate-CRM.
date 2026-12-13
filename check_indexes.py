from sqlalchemy import text
from app.database import engine

with engine.connect() as conn:
    result = conn.execute(
        text("""
            SELECT tablename, indexname, indexdef
            FROM pg_indexes
            WHERE schemaname = current_schema()
            AND tablename IN (
                'agents',
                'customers',
                'leads',
                'properties'
            )
            ORDER BY tablename, indexname
        """)
    )

    for row in result:
        print(row)