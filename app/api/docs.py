"""
Documentation API endpoints
"""

from fastapi import APIRouter
from fastapi.openapi.docs import get_redoc_html, get_swagger_ui_html
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles

router = APIRouter(tags=["docs"])


@router.get("/openapi", include_in_schema=False)
def custom_swagger():
    """Custom Swagger UI endpoint"""
    return get_swagger_ui_html(
        openapi_url="/openapi.json",
        title="Qlogg API - Swagger",
        swagger_favicon_url="/static/favicon.ico",
    )


@router.get("/redoc", include_in_schema=False)
def custom_redoc():
    """Custom ReDoc endpoint"""
    return get_redoc_html(
        openapi_url="/openapi.json",
        title="Qlogg API - ReDoc",
        redoc_favicon_url="/static/favicon.ico",
    )


@router.get("/rapidoc", response_class=HTMLResponse, include_in_schema=False)
async def rapidoc():
    """RapiDoc API documentation"""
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
