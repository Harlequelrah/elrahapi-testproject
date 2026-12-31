from app.todo.models import Todo
from app.todo.schemas import (
    TodoCreateModel,
    TodoFullReadModel,
    TodoPatchModel,
    TodoReadModel,
    TodoUpdateModel,
)
from app.settings.config.database_config import session_manager
from elrahapi.crud.crud_forgery import CrudForgery
from elrahapi.crud.crud_models import CrudModels

todo_crud_models = CrudModels(
    entity_name="todo",
    primary_key_name="id",
    SQLAlchemyModel=Todo,
    ReadModel=TodoReadModel,
    CreateModel=TodoCreateModel,
    UpdateModel=TodoUpdateModel,
    PatchModel=TodoPatchModel,
    FullReadModel=TodoFullReadModel,
)
todo_crud = CrudForgery(crud_models=todo_crud_models, session_manager=session_manager)
