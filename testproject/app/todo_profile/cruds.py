from app.todo_profile.models import TodoProfile
from app.todo_profile.schemas import (
    TodoProfileCreateModel,
    TodoProfileFullReadModel,
    TodoProfilePatchModel,
    TodoProfileReadModel,
    TodoProfileUpdateModel,
)
from app.settings.config.database_config import session_manager
from elrahapi.crud.crud_forgery import CrudForgery
from elrahapi.crud.crud_models import CrudModels

todo_profile_crud_models = CrudModels(
    entity_name="todo_profile",
    primary_key_name="id",
    SQLAlchemyModel=TodoProfile,
    ReadModel=TodoProfileReadModel,
    CreateModel=TodoProfileCreateModel,
    UpdateModel=TodoProfileUpdateModel,
    PatchModel=TodoProfilePatchModel,
    FullReadModel=TodoProfileFullReadModel,
)
todo_profile_crud = CrudForgery(
    crud_models=todo_profile_crud_models, session_manager=session_manager
)
