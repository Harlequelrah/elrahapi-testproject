from contextlib import asynccontextmanager

from app.settings.auth.routers import (
    privilege_router,
    role_privilege_router,
    role_router,
    user_privilege_router,
    user_role_router,
    user_router,
)
from app.settings.config.database_config import database_manager
from app.settings.config.database_config import session_manager
from app.settings.config.auth_config import authentication
from app.settings.config.otp_auth_setup import otp_auth_router
from app.settings.database.base import Base
from app.settings.logger.model import LogModel
from app.settings.logger.router import logger_router
from app.settings.websocket.router import websocket_manager, websocket_router
from app.todo.router import todo_router
from app.todo_a.router import todo_a_router
from app.todo_a_c.router import todo_a_c_router
from app.todo_b.router import todo_b_router
from app.todo_c.router import todo_c_router
from app.todo_profile.router import todo_profile_router
from elrahapi.middleware.error_middleware import ErrorHandlingMiddleware
from elrahapi.middleware.log_middleware import LoggerMiddleware
from elrahapi.middleware.middleware_helper import MiddlewareHelper
from fastapi import FastAPI


@asynccontextmanager
async def lifespan(_: FastAPI):
    await database_manager.create_tables(target_metadata=Base.metadata)
    yield


app = FastAPI(root_path="/api", lifespan=lifespan)


@app.get("/")
async def hello():
    return {"message": "hello"}


app.include_router(todo_router)
app.include_router(todo_a_router)
app.include_router(todo_b_router)
app.include_router(todo_c_router)
app.include_router(todo_profile_router)
app.include_router(todo_a_c_router)
# Standard authentication is disabled while testing OTP authentication.
# app.include_router(authentication_router)
app.include_router(otp_auth_router)
app.include_router(user_router)
app.include_router(role_router)
app.include_router(privilege_router)
app.include_router(role_privilege_router)
app.include_router(user_role_router)
app.include_router(user_privilege_router)

app.include_router(logger_router)
app.include_router(websocket_router)

middleware_helper = MiddlewareHelper(
    LogModel=LogModel,
    session_manager=session_manager,
    websocket_manager=websocket_manager,
    authentication=authentication,
)

app.add_middleware(
    ErrorHandlingMiddleware,
    middleware_helper=middleware_helper,
)
app.add_middleware(LoggerMiddleware, middleware_helper=middleware_helper)
