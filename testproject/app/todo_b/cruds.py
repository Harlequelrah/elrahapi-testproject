from app.todo_b.models import TodoB
from app.todo_b.schemas import (
    TodoBCreateModel,
    TodoBFullReadModel,
    TodoBPatchModel,
    TodoBReadModel,
    TodoBUpdateModel,
)
from app.settings.config.database_config import session_manager
from elrahapi.crud.crud_forgery import CrudForgery
from elrahapi.crud.crud_models import CrudModels

todo_b_crud_models = CrudModels(
    entity_name="todo_b",
    primary_key_name="id",
    SQLAlchemyModel=TodoB,
    ReadModel=TodoBReadModel,
    CreateModel=TodoBCreateModel,
    UpdateModel=TodoBUpdateModel,
    PatchModel=TodoBPatchModel,
    FullReadModel=TodoBFullReadModel,
)
todo_b_crud = CrudForgery(crud_models=todo_b_crud_models, session_manager=session_manager)
