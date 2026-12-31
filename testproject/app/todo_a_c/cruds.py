from app.todo_a_c.models import TodoAC
from app.todo_a_c.schemas import (
    TodoACreateModel,
    TodoAFullReadModel,
    TodoAPatchModel,
    TodoAReadModel,
    TodoAUpdateModel,
)
from app.settings.config.database_config import session_manager
from elrahapi.crud.crud_forgery import CrudForgery
from elrahapi.crud.crud_models import CrudModels

todo_a_c_crud_models = CrudModels(
    entity_name="todo_a_c",
    primary_key_name="id",
    SQLAlchemyModel=TodoAC,
    ReadModel=TodoAReadModel,
    CreateModel=TodoACreateModel,
    UpdateModel=TodoAUpdateModel,
    PatchModel=TodoAPatchModel,
    FullReadModel=TodoAFullReadModel,
)
todo_a_c_crud = CrudForgery(
    crud_models=todo_a_c_crud_models, session_manager=session_manager
)
