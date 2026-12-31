import asyncio

from app.settings.config.database_config import database_manager
from app.settings.database.base import Base
from app.settings.logger.model import LogModel
from app.settings.auth.models import (
    Privilege,
    Role,
    RolePrivilege,
    User,
    UserPrivilege,
    UserRole,
)
from app.todo.models import Todo
from app.todo_a.models import TodoA
from app.todo_a_c.models import TodoAC
from app.todo_b.models import TodoB
from app.todo_c.models import TodoC
from app.todo_profile.models import TodoProfile

asyncio.run(database_manager.create_tables(target_metadata=Base.metadata))
