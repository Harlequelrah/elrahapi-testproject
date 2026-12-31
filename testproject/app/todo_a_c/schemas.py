from pydantic import BaseModel, ConfigDict


class TodoACreateModel(BaseModel):
    todo_a_id: int
    todo_c_id: int


class TodoAUpdateModel(BaseModel):
    todo_a_id: int
    todo_c_id: int


class TodoAPatchModel(BaseModel):
    todo_a_id: int | None = None
    todo_c_id: int | None = None


class TodoAReadModel(BaseModel):
    id: int
    todo_a_id: int
    todo_c_id: int

    model_config = ConfigDict(from_attributes=True)


class TodoAFullReadModel(TodoAReadModel):
    pass
