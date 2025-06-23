"""
The auth module provides authentication and authorization functionality for the application.

We will use authlib to handle OAuth2 authentication with GitHub.
"""

import secrets
import uuid
from datetime import datetime, timedelta
from typing import Any, Dict, Optional

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from authlib.integrations.starlette_client import OAuth
from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.core.settings import settings

# password hashing with argon2
ph = PasswordHasher()

# JWT token handling
security = HTTPBearer()

# OAuth setup
oauth = OAuth()


def register_github_oauth():
    """Register GitHub OAuth client with current settings"""
    if settings.GITHUB_CLIENT_ID and settings.GITHUB_CLIENT_SECRET:
        # clear any existing github client first
        if hasattr(oauth, "_clients") and "github" in oauth._clients:
            del oauth._clients["github"]

        oauth.register(
            name="github",
            client_id=settings.GITHUB_CLIENT_ID,
            client_secret=settings.GITHUB_CLIENT_SECRET,
            authorize_url="https://github.com/login/oauth/authorize",
            access_token_url="https://github.com/login/oauth/access_token",
            api_base_url="https://api.github.com/",
            client_kwargs={"scope": "user:email"},
        )


# register GitHub OAuth on import
register_github_oauth()


class AuthManager:
    """Authentication and authorization manager"""

    def __init__(self):
        self.secret_key = settings.SECRET_KEY
        self.algorithm = "HS256"
        self.access_token_expire_minutes = settings.ACCESS_TOKEN_EXPIRE_MINUTES

    def create_access_token(
        self, data: Dict[str, Any], expires_delta: Optional[timedelta] = None
    ) -> str:
        """Create JWT access token"""
        to_encode = data.copy()
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(
                minutes=self.access_token_expire_minutes
            )

        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(to_encode, self.secret_key, algorithm=self.algorithm)
        return encoded_jwt

    def verify_token(self, token: str) -> Dict[str, Any]:
        """Verify and decode JWT token"""
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            return payload
        except jwt.ExpiredSignatureError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token expired",
                headers={"WWW-Authenticate": "Bearer"},
            )
        except jwt.PyJWTError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Could not validate credentials",
                headers={"WWW-Authenticate": "Bearer"},
            )

    def hash_password(self, password: str) -> str:
        """Hash password using argon2"""
        return ph.hash(password)

    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """Verify password against hash"""
        try:
            ph.verify(hashed_password, plain_password)
            return True
        except VerifyMismatchError:
            return False

    def generate_state(self) -> str:
        """Generate secure random state for OAuth"""
        return secrets.token_urlsafe(32)


# global auth manager instance
auth_manager = AuthManager()


async def get_current_user(
    request: Request, credentials: HTTPAuthorizationCredentials = Depends(security)
) -> Dict[str, Any]:
    """Get current authenticated user from JWT token"""
    token = credentials.credentials
    payload = auth_manager.verify_token(token)

    user_id = payload.get("sub")
    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # fetch user from database
    user = await request.app.state.db.fetchone(
        "SELECT * FROM users WHERE id = ? AND deleted_at IS NULL", (user_id,)
    )

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not user.get("is_active"):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Inactive user",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return user


async def get_current_admin_user(
    current_user: Dict[str, Any] = Depends(get_current_user),
) -> Dict[str, Any]:
    """Get current authenticated admin user"""
    if not current_user.get("is_admin"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient permissions"
        )
    return current_user


async def create_user(
    db,
    github_id: int,
    username: str,
    email: Optional[str] = None,
    avatar_url: Optional[str] = None,
    access_token: Optional[str] = None,
    refresh_token: Optional[str] = None,
) -> str:
    """Create a new user in the database"""
    user_id = str(uuid.uuid4())

    await db.execute(
        """
        INSERT INTO users 
        (id, github_id, username, email, avatar_url, access_token, refresh_token)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (user_id, github_id, username, email, avatar_url, access_token, refresh_token),
    )
    await db.commit()

    return user_id


async def update_user_tokens(
    db,
    user_id: str,
    access_token: Optional[str] = None,
    refresh_token: Optional[str] = None,
) -> None:
    """Update user's OAuth tokens"""
    await db.execute(
        """
        UPDATE users 
        SET access_token = ?, refresh_token = ?, modified_at = CURRENT_TIMESTAMP
        WHERE id = ?
        """,
        (access_token, refresh_token, user_id),
    )
    await db.commit()


async def require_auth(request: Request):
    """Dependency to require authentication for protected routes"""
    from fastapi.responses import RedirectResponse

    user_id = request.session.get("user_id")
    if not user_id:
        return RedirectResponse(url="/login", status_code=302)

    # get user data
    db = request.app.state.db
    user = await db.fetchone(
        "SELECT * FROM users WHERE id = ? AND deleted_at IS NULL", (user_id,)
    )

    if not user or not user.get("is_active"):
        request.session.clear()
        return RedirectResponse(url="/login", status_code=302)

    return user


async def require_admin(request: Request):
    """Dependency to require admin authentication"""
    from fastapi.responses import RedirectResponse
    from fastapi.templating import Jinja2Templates

    user = await require_auth(request)
    if isinstance(user, RedirectResponse):
        return user

    if not user.get("is_admin"):
        templates = Jinja2Templates(directory=str(settings.TEMPLATES_DIR))
        return templates.TemplateResponse(
            "errors/403.html",
            {"request": request, "user": user, "title": "Access Denied"},
            status_code=403,
        )

    return user
