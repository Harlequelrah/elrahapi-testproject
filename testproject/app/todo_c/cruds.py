from app.todo_c.models import TodoC
from app.todo_c.schemas import (
    TodoCCreateModel,
    TodoCFullReadModel,
    TodoCPatchModel,
    TodoCReadModel,
    TodoCUpdateModel,
)
from app.settings.config.database_config import session_manager
from elrahapi.crud.crud_forgery import CrudForgery
from elrahapi.crud.crud_models import CrudModels

todo_c_crud_models = CrudModels(
    entity_name="todo_c",
    primary_key_name="id",
    SQLAlchemyModel=TodoC,
    ReadModel=TodoCReadModel,
    CreateModel=TodoCCreateModel,
    UpdateModel=TodoCUpdateModel,
    PatchModel=TodoCPatchModel,
    FullReadModel=TodoCFullReadModel,
)
todo_c_crud = CrudForgery(crud_models=todo_c_crud_models, session_manager=session_manager)
