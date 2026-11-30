
import asyncio

from backend.app.database.database import (
    DATABASE_PATH,
    check_database_connection,
    close_db,
)


async def main():

    print("\n===== SQLITE DATABASE TEST =====")

    connected = await check_database_connection()

    print("Database connection:", connected)
    print("Database location:", DATABASE_PATH)

    assert connected is True

    print("\nSQLITE CONNECTION TEST PASSED!")

    await close_db()


if __name__ == "__main__":
    asyncio.run(main())
