from sqlalchemy import text

from app.database import engine


ALLOWED_LEAD_STATUSES = {
    "new",
    "contacted",
    "qualified",
    "converted",
    "lost",
}

ALLOWED_PROPERTY_TYPES = {
    "house",
    "apartment",
    "plot",
    "commercial",
}

ALLOWED_PROPERTY_STATUSES = {
    "available",
    "sold",
    "rented",
    "pending",
}


QUERIES = {
    "Lead statuses": text("""
        SELECT status, COUNT(*) AS total
        FROM leads
        GROUP BY status
        ORDER BY status;
    """),

    "Property types": text("""
        SELECT property_type, COUNT(*) AS total
        FROM properties
        GROUP BY property_type
        ORDER BY property_type;
    """),

    "Property statuses": text("""
        SELECT status, COUNT(*) AS total
        FROM properties
        GROUP BY status
        ORDER BY status;
    """),

    "Invalid property prices": text("""
        SELECT id, price
        FROM properties
        WHERE price <= 0
        ORDER BY id;
    """),
}


def audit_business_data():

    print("\n========== BUSINESS DATA AUDIT ==========\n")

    try:
        with engine.connect() as connection:

            database_name = connection.execute(
                text("SELECT current_database();")
            ).scalar_one()

            print(f"Connected database: {database_name}")

            print("\n========== LEAD STATUSES ==========")

            lead_rows = connection.execute(
                QUERIES["Lead statuses"]
            ).fetchall()

            if not lead_rows:
                print("No lead records found.")

            for row in lead_rows:
                status = row.status
                total = row.total

                result = (
                    "ALLOWED"
                    if status in ALLOWED_LEAD_STATUSES
                    else "INVALID"
                )

                print(f"{status}: {total} record(s) - {result}")

            print("\n========== PROPERTY TYPES ==========")

            type_rows = connection.execute(
                QUERIES["Property types"]
            ).fetchall()

            if not type_rows:
                print("No property records found.")

            for row in type_rows:
                property_type = row.property_type
                total = row.total

                result = (
                    "ALLOWED"
                    if property_type in ALLOWED_PROPERTY_TYPES
                    else "INVALID"
                )

                print(
                    f"{property_type}: {total} record(s) - {result}"
                )

            print("\n========== PROPERTY STATUSES ==========")

            status_rows = connection.execute(
                QUERIES["Property statuses"]
            ).fetchall()

            if not status_rows:
                print("No property records found.")

            for row in status_rows:
                status = row.status
                total = row.total

                result = (
                    "ALLOWED"
                    if status in ALLOWED_PROPERTY_STATUSES
                    else "INVALID"
                )

                print(f"{status}: {total} record(s) - {result}")

            print("\n========== PROPERTY PRICE CHECK ==========")

            invalid_prices = connection.execute(
                QUERIES["Invalid property prices"]
            ).fetchall()

            if not invalid_prices:
                print("PASS: No zero or negative property prices found.")

            else:
                print(
                    "INVALID: These properties have non-positive prices:"
                )

                for row in invalid_prices:
                    print(
                        f"Property ID: {row.id}, Price: {row.price}"
                    )

            print("\n========== AUDIT COMPLETED ==========")

    except Exception as error:
        print(f"\nAUDIT FAILED: {error}")

    finally:
        engine.dispose()


if __name__ == "__main__":
    audit_business_data()
