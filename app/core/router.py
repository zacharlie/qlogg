"""
individual routes are defined in the app/api/ module

this module imports those routes as a list and iterates them
to apply app.include_router providing the capacity to version
or easily include and exclude given routes.
"""

from fastapi import FastAPI

from app.api import docs
from app.api.auth import login, register
from app.api.pages import login as login_pages
from app.api.pages import main as main_pages


def register_app_routes(app: FastAPI):
    app.include_router(docs.router)
    # auth endpoints
    app.include_router(login.router)
    app.include_router(register.router)
    app.include_router(login_pages.router)  # auth page endpoints
    # main page
    app.include_router(main_pages.router)
