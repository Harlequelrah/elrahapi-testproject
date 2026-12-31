from pydantic import BaseModel, ConfigDict


class TodoBCreateModel(BaseModel):
    content: str


class TodoBUpdateModel(BaseModel):
    content: str


class TodoBPatchModel(BaseModel):
    content: str | None = None


class TodoBReadModel(BaseModel):
    id: int
    content: str
    todo_a_id: int | None

    model_config = ConfigDict(from_attributes=True)


class TodoBFullReadModel(TodoBReadModel):
    pass
