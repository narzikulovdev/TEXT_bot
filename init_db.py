#!/usr/bin/env python3
"""Initialize database tables"""
import asyncio
import os
from sqlalchemy.ext.asyncio import create_async_engine
from database.base import Base

async def init_db():
    """Initialize database with tables"""
    # Use the same DATABASE_URL from config
    database_url = "postgresql+asyncpg://postgres:password@postgres/test_bot"

    engine = create_async_engine(database_url, echo=True)

    try:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        print("✅ Database tables created successfully!")
    except Exception as e:
        print(f"❌ Error creating tables: {e}")
        return False

    await engine.dispose()
    return True

if __name__ == "__main__":
    success = asyncio.run(init_db())
    exit(0 if success else 1)
