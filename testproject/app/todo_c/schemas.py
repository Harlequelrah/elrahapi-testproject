from pydantic import BaseModel, ConfigDict


class TodoCCreateModel(BaseModel):
    content: str


class TodoCUpdateModel(BaseModel):
    content: str


class TodoCPatchModel(BaseModel):
    content: str | None = None


class TodoCReadModel(BaseModel):
    id: int
    content: str

    model_config = ConfigDict(from_attributes=True)


class TodoCFullReadModel(TodoCReadModel):
    pass
