from pydantic import BaseModel, ConfigDict


class TodoProfileCreateModel(BaseModel):
    content: str


class TodoProfileUpdateModel(BaseModel):
    content: str


class TodoProfilePatchModel(BaseModel):
    content: str | None = None


class TodoProfileReadModel(BaseModel):
    id: int
    content: str

    model_config = ConfigDict(from_attributes=True)


class TodoProfileFullReadModel(TodoProfileReadModel):
    pass
