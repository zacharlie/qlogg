"""
API routes and endpoints
"""

# from fastapi import APIRouter
# from fastapi.responses import RedirectResponse
# from fastapi.staticfiles import StaticFiles

# router = APIRouter()


# @router.get("/", response_class=RedirectResponse)
# async def root():
#     """Redirect root to docs"""
#     return RedirectResponse(url="/docs", status_code=302)


# def include_static_docs(app):
#     # mount static files at /docs
#     app.mount(
#         "/docs",
#         StaticFiles(directory=app.state.settings.STATIC_DIR, html=True),
#         name="docs",
#     )
