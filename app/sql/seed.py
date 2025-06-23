"""
Initial seed data
"""

import uuid


async def create_demo_users(db):
    """Create demo users for development"""
    demo_users = [
        {
            "id": str(uuid.uuid4()),
            "email": "admin@qlogg.dev",
            "username": "admin",
            "is_admin": True,
        },
        {
            "id": str(uuid.uuid4()),
            "email": "reviewer@qlogg.dev",
            "username": "reviewer",
            "is_admin": False,
        },
        {
            "id": str(uuid.uuid4()),
            "email": "demo@qlogg.dev",
            "username": "demo",
            "is_admin": False,
        },
    ]

    for user in demo_users:
        # check if user already exists
        existing = await db.fetchone(
            "SELECT id FROM users WHERE email = ? AND deleted_at IS NULL",
            (user["email"],),
        )

        if not existing:
            await db.execute(
                """INSERT INTO users (id, email, username, is_active, is_admin, created_at, modified_at)
                   VALUES (?, ?, ?, 1, ?, datetime('now'), datetime('now'))""",
                (user["id"], user["email"], user["username"], user["is_admin"]),
            )
