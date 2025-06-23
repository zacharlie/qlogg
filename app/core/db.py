"""
database connection and session management with aiosqlite
"""

from contextlib import asynccontextmanager
from logging import Logger
from pathlib import Path
from typing import Any, AsyncGenerator

import aiosqlite


class DatabaseManager:
    """Async SQLite database manager"""

    def __init__(self, app, db_path: str | Path | None = None):
        """Initialize database manager with app reference for logging"""
        self.app = app
        self.db_path = db_path or "app/data/db/qlogg.db"
        self.connection: aiosqlite.Connection | None = None

    @property
    def logger(self) -> Logger:
        """Get logger from app state"""
        return (
            self.app.state.logger
            if hasattr(self.app.state, "logger")
            else self.app.logger
        )

    async def initialize(self) -> None:
        """Initialize database and create tables"""
        # ensure directory exists
        db_path = Path(self.db_path)
        db_path.parent.mkdir(parents=True, exist_ok=True)

        # create connection
        self.connection = await aiosqlite.connect(self.db_path)

        # enable foreign keys
        await self.connection.execute("PRAGMA foreign_keys = ON")

        # create tables
        await self._create_tables()
        await self.connection.commit()

        # seed demo users in development
        settings = getattr(self.app.state, "settings", None)
        if not settings:
            from app.core.settings import settings

        if settings.DEBUG:
            await self._seed_demo_users()
            await self.connection.commit()

        self.logger.info(f"Database initialized at {self.db_path}")

    async def _seed_demo_users(self) -> None:
        """Create demo users for development"""
        from app.sql.seed import create_demo_users

        await create_demo_users(self)

    async def _create_tables(self) -> None:
        """Create application tables"""

        # users table
        await self.connection.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id TEXT PRIMARY KEY,
                github_id INTEGER UNIQUE,
                username TEXT NOT NULL,
                email TEXT,
                avatar_url TEXT,
                access_token TEXT,
                refresh_token TEXT,
                is_active BOOLEAN DEFAULT 1,
                is_admin BOOLEAN DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                modified_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                deleted_at TIMESTAMP NULL,
                metadata JSON DEFAULT '{}'
            )
        """
        )

        # releases table
        await self.connection.execute(
            """
            CREATE TABLE IF NOT EXISTS releases (
                id TEXT PRIMARY KEY,
                version_number TEXT NOT NULL UNIQUE,
                name TEXT,
                description TEXT,
                release_date DATE,
                is_published BOOLEAN DEFAULT 0,
                source_url TEXT,
                raw_response JSON,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                modified_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                deleted_at TIMESTAMP NULL,
                metadata JSON DEFAULT '{}'
            )
        """
        )

        # entries table
        await self.connection.execute(
            """
            CREATE TABLE IF NOT EXISTS entries (
                id TEXT PRIMARY KEY,
                release_id TEXT,
                category TEXT,
                raw_content TEXT,
                inferred_content TEXT,
                final_content TEXT,
                inferred_category TEXT,
                entry_quality INTEGER DEFAULT 0,
                transformation_quality INTEGER DEFAULT 0,
                source_created_at TIMESTAMP,
                source_modified_at TIMESTAMP,
                source_url TEXT,
                raw_response JSON,
                raw_response_hash TEXT,
                related_entries JSON DEFAULT '[]',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                modified_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                deleted_at TIMESTAMP NULL,
                metadata JSON DEFAULT '{}',
                FOREIGN KEY (release_id) REFERENCES releases (id)
            )
        """
        )

        # create indexes
        await self.connection.execute(
            "CREATE INDEX IF NOT EXISTS idx_users_github_id ON users(github_id)"
        )
        await self.connection.execute(
            "CREATE INDEX IF NOT EXISTS idx_entries_release_id ON entries(release_id)"
        )
        await self.connection.execute(
            "CREATE INDEX IF NOT EXISTS idx_entries_category ON entries(category)"
        )

    @asynccontextmanager
    async def get_connection(self) -> AsyncGenerator[aiosqlite.Connection, None]:
        """Get a database connection context manager"""
        if not self.connection:
            raise RuntimeError("Database not initialized")
        yield self.connection

    async def execute(self, query: str, params: tuple = ()) -> aiosqlite.Cursor:
        """Execute a query and return cursor"""
        if not self.connection:
            raise RuntimeError("Database not initialized")
        return await self.connection.execute(query, params)

    async def fetchone(self, query: str, params: tuple = ()) -> dict[str, Any] | None:
        """Execute query and fetch one row as dict"""
        cursor = await self.execute(query, params)
        row = await cursor.fetchone()
        if row:
            columns = [desc[0] for desc in cursor.description]
            return dict(zip(columns, row))
        return None

    async def fetchall(self, query: str, params: tuple = ()) -> list[dict[str, Any]]:
        """Execute query and fetch all rows as list of dicts"""
        cursor = await self.execute(query, params)
        rows = await cursor.fetchall()
        columns = [desc[0] for desc in cursor.description]
        return [dict(zip(columns, row)) for row in rows]

    async def commit(self) -> None:
        """Commit current transaction"""
        if self.connection:
            await self.connection.commit()

    async def close(self) -> None:
        """Close database connection"""
        if self.connection:
            await self.connection.close()
            self.connection = None
            self.logger.info("Database connection closed")


async def init_database():
    """Initialize database for testing/standalone use"""
    from app.core.settings import settings

    # create a minimal app-like object for logging
    class MinimalApp:
        def __init__(self):
            self.state = type(
                "obj", (object,), {"logger": settings.logger, "settings": settings}
            )()

    app = MinimalApp()
    db = DatabaseManager(app)
    await db.initialize()
    await db.close()

    settings.logger.info("Database initialization completed successfully")
