
import asyncio

from sqlalchemy import inspect

from backend.app.database.database import (
    engine,
    init_db,
    close_db,
)


async def main():

    print("\n===== DATABASE MODEL INITIALIZATION =====")

    await init_db()

    async with engine.connect() as connection:
        table_names = await connection.run_sync(
            lambda sync_connection: inspect(
                sync_connection
            ).get_table_names()
        )

    expected_tables = {
        "support_tickets",
        "agent_executions",
        "support_decisions",
        "communication_logs",
    }

    print("Created tables:")
    for table in sorted(table_names):
        print("-", table)

    assert expected_tables.issubset(set(table_names))

    print("\nALL FOUR DATABASE TABLES VERIFIED!")

    await close_db()


if __name__ == "__main__":
    asyncio.run(main())
