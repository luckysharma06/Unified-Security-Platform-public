
from usp.database.connection import DATABASE_PATH, get_connection
from usp.database.schema import initialize_database


def main():
    """Initialize the USP database and verify its tables."""

    print("Initializing USP database...")

    # Create the database and its tables
    initialize_database()

    print(f"\nDatabase created successfully!")
    print(f"Database location: {DATABASE_PATH}")

    # Verify the database tables
    connection = get_connection()

    try:
        tables = connection.execute(
            """
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
            AND name NOT LIKE 'sqlite_%'
            ORDER BY name
            """
        ).fetchall()

        print("\nAvailable database tables:")

        for table in tables:
            print(f"- {table['name']}")

        print("\nDatabase initialization completed.")

    finally:
        connection.close()


if __name__ == "__main__":
    main()
