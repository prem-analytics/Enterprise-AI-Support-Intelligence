
from pathlib import Path

from sqlalchemy import text
from sqlalchemy.engine import URL
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase


# Project root directory
PROJECT_ROOT = Path(__file__).resolve().parents[3]

# Database storage directory
DATA_DIR = PROJECT_ROOT / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

# SQLite database file
DATABASE_PATH = DATA_DIR / "support_intelligence.db"

# SQLAlchemy asynchronous database URL
DATABASE_URL = URL.create(
    drivername="sqlite+aiosqlite",
    database=str(DATABASE_PATH),
)

# Asynchronous database engine
engine = create_async_engine(
    DATABASE_URL,
    echo=False,
)

# Session factory
AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
)

# Base class for database models
class Base(DeclarativeBase):
    pass


# Initialize database tables
async def init_db():
    async with engine.begin() as connection:
        await connection.run_sync(
            Base.metadata.create_all
        )


# Database session dependency
async def get_db():
    async with AsyncSessionLocal() as session:
        yield session


# Close database connections
async def close_db():
    await engine.dispose()


# Verify database connectivity
async def check_database_connection():
    async with engine.connect() as connection:
        result = await connection.execute(
            text("SELECT 1")
        )

        return result.scalar_one() == 1
# Register all SQLAlchemy models before creating tables.
from backend.app.database import models