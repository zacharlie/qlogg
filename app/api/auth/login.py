"""
Authentication endpoints for GitHub OAuth
"""

import json
import uuid
from typing import Any, Dict

from fastapi import APIRouter, Depends, Form, HTTPException, Request, status
from fastapi.responses import RedirectResponse
from starlette.responses import JSONResponse

from app.core.auth import auth_manager, create_user, oauth, update_user_tokens
from app.models.api import LoginResponse, UserResponse

router = APIRouter(prefix="/auth", tags=["authentication"])


@router.get("/login")
async def login(request: Request):
    """Initiate GitHub OAuth login"""
    # check if GitHub OAuth is configured
    settings = request.app.state.settings
    if not settings.GITHUB_CLIENT_ID or not settings.GITHUB_CLIENT_SECRET:
        return RedirectResponse(
            url="/login?error=oauth_not_configured", status_code=302
        )

    github = oauth.create_client("github")
    if not github:
        return RedirectResponse(
            url="/login?error=oauth_not_configured", status_code=302
        )

    # generate and store state for CSRF protection
    state = auth_manager.generate_state()
    request.session["oauth_state"] = state

    # use the configured redirect URI from settings
    redirect_uri = settings.GITHUB_REDIRECT_URI
    request.app.state.logger.info(f"Using redirect URI: {redirect_uri}")
    return await github.authorize_redirect(request, redirect_uri, state=state)


@router.post("/login")
async def login_form(
    request: Request,
    email: str = Form(...),
    password: str = Form(...),
):
    """Handle email/password login form submission"""
    try:
        db = request.app.state.db

        # find user by email
        user = await db.fetchone(
            "SELECT * FROM users WHERE email = ? AND deleted_at IS NULL",
            (email,),
        )

        if not user:
            return RedirectResponse(
                url="/login?error=invalid_credentials", status_code=302
            )

        # for demo purposes, accept simple passwords
        # in production, use proper password hashing
        demo_passwords = {
            "admin@qlogg.dev": "admin123",
            "reviewer@qlogg.dev": "reviewer123",
            "demo@qlogg.dev": "demo123",
        }

        if email in demo_passwords and password == demo_passwords[email]:
            # create session
            request.session["user_id"] = user["id"]
            request.session["email"] = user["email"]

            return RedirectResponse(url="/dashboard", status_code=302)
        else:
            return RedirectResponse(
                url="/login?error=invalid_credentials", status_code=302
            )

    except Exception as e:
        request.app.state.logger.error(f"Login error: {e}")
        return RedirectResponse(
            url="/login?error=server_error",
            status_code=302,
        )


@router.get("/github/callback", name="auth_callback")
async def auth_callback(request: Request):
    """Handle GitHub OAuth callback"""
    github = oauth.create_client("github")
    if not github:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="GitHub OAuth not configured",
        )

    # verify state parameter for CSRF protection
    state = request.query_params.get("state")
    stored_state = request.session.get("oauth_state")

    if not state or state != stored_state:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid state parameter"
        )

    # clear stored state
    request.session.pop("oauth_state", None)

    try:
        # exchange code for token
        request.app.state.logger.info("Starting token exchange...")
        token = await github.authorize_access_token(request)
        request.app.state.logger.info(f"Token exchange successful: {type(token)}")

        # get user info from GitHub
        request.app.state.logger.info("Fetching user info from GitHub...")
        user_resp = await github.get("user", token=token)
        user_data = user_resp.json()
        request.app.state.logger.info(
            f"User data received: {user_data.get('login', 'unknown')}"
        )

        # get user email if not public
        if not user_data.get("email"):
            emails_resp = await github.get("user/emails", token=token)
            emails = emails_resp.json()
            primary_email = next(
                (email["email"] for email in emails if email["primary"]), None
            )
            user_data["email"] = primary_email

        # check if user exists
        db = request.app.state.db
        existing_user = await db.fetchone(
            "SELECT * FROM users WHERE github_id = ? AND deleted_at IS NULL",
            (user_data["id"],),
        )

        if existing_user:
            # update existing user tokens
            await update_user_tokens(
                db,
                existing_user["id"],
                access_token=token.get("access_token"),
                refresh_token=token.get("refresh_token"),
            )
            user_id = existing_user["id"]
        else:
            # create new user
            user_id = await create_user(
                db,
                github_id=user_data["id"],
                username=user_data["login"],
                email=user_data.get("email"),
                avatar_url=user_data.get("avatar_url"),
                access_token=token.get("access_token"),
                refresh_token=token.get("refresh_token"),
            )

        # create JWT token
        jwt_token = auth_manager.create_access_token(
            data={"sub": user_id, "username": user_data["login"]}
        )

        # get updated user data
        user = await db.fetchone(
            "SELECT * FROM users WHERE id = ? AND deleted_at IS NULL", (user_id,)
        )

        # store token in session for frontend
        request.session["access_token"] = jwt_token
        request.session["user_id"] = user_id

        # redirect to dashboard
        return RedirectResponse(url="/dashboard", status_code=status.HTTP_302_FOUND)

    except Exception as e:
        request.app.state.logger.error(f"OAuth callback error: {e}")
        import traceback

        request.app.state.logger.error(
            f"OAuth callback traceback: {traceback.format_exc()}"
        )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"OAuth authentication failed: {str(e)}",
        )


@router.post("/logout")
async def logout(request: Request):
    """Logout user and clear session"""
    request.session.clear()
    return {"message": "Successfully logged out"}


@router.get("/me")
async def get_current_user_info(request: Request):
    """Get current user information from session"""
    user_id = request.session.get("user_id")
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated"
        )

    db = request.app.state.db
    user = await db.fetchone(
        "SELECT * FROM users WHERE id = ? AND deleted_at IS NULL", (user_id,)
    )

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found"
        )

    # parse metadata if it exists
    metadata = {}
    if user.get("metadata"):
        try:
            metadata = json.loads(user["metadata"])
        except json.JSONDecodeError:
            pass

    return UserResponse(
        id=user["id"],
        github_id=user["github_id"],
        username=user["username"],
        email=user["email"],
        avatar_url=user["avatar_url"],
        is_active=bool(user["is_active"]),
        is_admin=bool(user["is_admin"]),
        created_at=user["created_at"],
        modified_at=user["modified_at"],
    )
