"""
individual routes are defined in the app/api/ module

this module imports those routes as a list and iterates them
to apply app.include_router providing the capacity to version
or easily include and exclude given routes.
"""

from fastapi import FastAPI

from app.api import docs


def register_app_routes(app: FastAPI):
    app.include_router(docs.router)  # include apidocs at root
