from pydantic import BaseModel, ConfigDict, Field

from app.todo_b.schemas import TodoBReadModel
from app.todo_profile.schemas import TodoProfileReadModel


class TodoACreateModel(BaseModel):
    content: str


class TodoAUpdateModel(BaseModel):
    content: str


class TodoAPatchModel(BaseModel):
    content: str | None = None


class TodoAReadModel(BaseModel):
    id: int
    content: str

    model_config = ConfigDict(from_attributes=True)


class TodoAFullReadModel(TodoAReadModel):
    todos: list[TodoBReadModel] = Field(default_factory=list)
    profile: TodoProfileReadModel | None = None


class TodoACustomResponseModel(TodoAReadModel):
    response_kind: str = "custom-todo-a-response"
