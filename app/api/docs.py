"""
Documentation API endpoints
"""

from fastapi import APIRouter, Depends, Request
from fastapi.openapi.docs import get_redoc_html, get_swagger_ui_html
from fastapi.responses import HTMLResponse, RedirectResponse

from app.core.auth import require_auth

router = APIRouter(tags=["docs"])


@router.get("/", response_class=RedirectResponse)
async def root():
    """Redirect root to docs"""
    return RedirectResponse(url="/docs", status_code=302)


@router.get("/openapi", include_in_schema=False)
def custom_swagger(request: Request, user=Depends(require_auth)):
    """Custom Swagger UI endpoint"""
    if isinstance(user, RedirectResponse):
        return user

    return get_swagger_ui_html(
        openapi_url="/openapi.json",
        title="Qlogg API - Swagger",
        swagger_favicon_url="/static/favicon.ico",
    )


@router.get("/redoc", include_in_schema=False)
def custom_redoc(request: Request, user=Depends(require_auth)):
    """Custom ReDoc endpoint"""
    if isinstance(user, RedirectResponse):
        return user

    return get_redoc_html(
        openapi_url="/openapi.json",
        title="Qlogg API - ReDoc",
        redoc_favicon_url="/static/favicon.ico",
    )


@router.get("/rapidoc", response_class=HTMLResponse, include_in_schema=False)
async def rapidoc(request: Request, user=Depends(require_auth)):
    """RapiDoc API documentation"""
    if isinstance(user, RedirectResponse):
        return user

    return f"""
        <!doctype html>
        <html>
            <head>
                <meta charset="utf-8">
                <title>Qlogg API - RapiDoc</title>
                <script
                    type="module"
                    src="https://unpkg.com/rapidoc/dist/rapidoc-min.js"
                ></script>
            </head>
            <body>
                <rapi-doc 
                    spec-url="/openapi.json"
                    theme="dark"
                    show-header="false"
                    nav-bg-color="#1e293b"
                    primary-color="#10b981"
                ></rapi-doc>
            </body>
        </html>
    """


# # Public OpenAPI schema (required for docs to work)
# @router.get("/openapi.json", include_in_schema=False)
# async def get_openapi_schema(request: Request):
#     """Public OpenAPI schema for documentation"""
#     from fastapi.openapi.utils import get_openapi

#     return get_openapi(
#         title=request.app.title,
#         version=request.app.version,
#         description=request.app.description,
#         routes=request.app.routes,
#     )
