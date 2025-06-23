"""
Main page routes with authentication protection
"""

from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

from app.core.auth import require_admin, require_auth
from app.core.settings import settings

router = APIRouter(tags=["pages"])
templates = Jinja2Templates(directory=str(settings.TEMPLATES_DIR))


@router.get("/", response_class=RedirectResponse)
async def root():
    """Redirect root to dashboard"""
    return RedirectResponse(url="/dashboard", status_code=302)


# removed conflicting docs route - static files will handle /docs/*


@router.get("/dashboard", response_class=HTMLResponse)
async def dashboard(request: Request, user=Depends(require_auth)):
    """Main dashboard page"""
    if isinstance(user, RedirectResponse):
        return user

    return templates.TemplateResponse(
        "dashboard.html",
        {
            "request": request,
            "user": user,
            "title": "Dashboard",
            "user_authenticated": True,
            "current_user": user,
        },
    )


@router.get("/releases", response_class=HTMLResponse)
async def releases(request: Request, user=Depends(require_auth)):
    """Release management page"""
    if isinstance(user, RedirectResponse):
        return user

    return templates.TemplateResponse(
        "releases.html",
        {
            "request": request,
            "user": user,
            "title": "Releases",
            "user_authenticated": True,
            "current_user": user,
        },
    )


@router.get("/entries", response_class=HTMLResponse)
async def entries(request: Request, user=Depends(require_auth)):
    """Entry management page"""
    if isinstance(user, RedirectResponse):
        return user

    return templates.TemplateResponse(
        "entries.html", {"request": request, "user": user, "title": "Changelog Entries"}
    )


@router.get("/agents", response_class=HTMLResponse)
async def agents(request: Request, user=Depends(require_auth)):
    """Agent management page"""
    if isinstance(user, RedirectResponse):
        return user

    return templates.TemplateResponse(
        "agents.html", {"request": request, "user": user, "title": "AI Agents"}
    )


@router.get("/admin", response_class=HTMLResponse)
async def admin(request: Request, user=Depends(require_admin)):
    """Admin panel page"""
    if isinstance(user, RedirectResponse):
        return user

    return templates.TemplateResponse(
        "admin.html", {"request": request, "user": user, "title": "Admin Panel"}
    )


@router.get("/profile", response_class=HTMLResponse)
async def profile(request: Request, user=Depends(require_auth)):
    """User profile page"""
    if isinstance(user, RedirectResponse):
        return user

    return templates.TemplateResponse(
        "profile.html", {"request": request, "user": user, "title": "Profile"}
    )
