"""
User registration endpoints
"""

from fastapi import APIRouter, Form, HTTPException, Request
from fastapi.responses import RedirectResponse

router = APIRouter(prefix="/auth", tags=["registration"])


@router.post("/register")
async def register_user(
    request: Request,
    email: str = Form(...),
    password: str = Form(...),
    confirm_password: str = Form(...),
):
    """Register a new user with email and password"""
    try:
        if password != confirm_password:
            return RedirectResponse(
                url="/register?error=password_mismatch", status_code=302
            )

        db = request.app.state.db

        # check if user already exists
        existing_user = await db.fetchone(
            "SELECT id FROM users WHERE email = ? AND deleted_at IS NULL", (email,)
        )

        if existing_user:
            return RedirectResponse(url="/register?error=user_exists", status_code=302)

        # create new user
        import uuid

        user_id = str(uuid.uuid4())

        await db.execute(
            """INSERT INTO users (id, email, username, is_active, is_admin, created_at, modified_at) 
               VALUES (?, ?, ?, 1, 0, datetime('now'), datetime('now'))""",
            (user_id, email, email.split("@")[0]),
        )

        return RedirectResponse(url="/login?success=registered", status_code=302)

    except Exception as e:
        request.app.state.logger.error(f"Registration error: {e}")
        return RedirectResponse(url="/register?error=server_error", status_code=302)
