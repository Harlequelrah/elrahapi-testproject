from pydantic import BaseModel, ConfigDict


class TodoCreateModel(BaseModel):
    content: str
    is_done: bool = False


class TodoUpdateModel(BaseModel):
    content: str
    is_done: bool


class TodoPatchModel(BaseModel):
    content: str | None = None
    is_done: bool | None = None


class TodoReadModel(BaseModel):
    id: int
    content: str
    is_done: bool

    model_config = ConfigDict(from_attributes=True)


class TodoFullReadModel(TodoReadModel):
    pass
