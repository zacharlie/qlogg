"""
Login page rendering
"""

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

from app.core.settings import settings

router = APIRouter(tags=["auth-pages"])
templates = Jinja2Templates(directory=str(settings.TEMPLATES_DIR))


@router.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    """Render login page"""
    # check if user is already logged in
    user_id = request.session.get("user_id")
    if user_id:
        return RedirectResponse(url="/dashboard", status_code=302)

    return templates.TemplateResponse(
        "auth/login.html",
        {
            "request": request,
            "github_client_id": settings.GITHUB_CLIENT_ID,
            "user_authenticated": False,
            "current_user": None,
        },
    )


@router.get("/logout")
async def logout_page(request: Request):
    """Handle logout and redirect to login"""
    request.session.clear()
    return RedirectResponse(url="/login?message=logged_out", status_code=302)
