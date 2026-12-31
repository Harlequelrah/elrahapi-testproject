from sqlalchemy import Boolean, Text
from sqlalchemy.orm import Mapped, mapped_column
from app.settings.database.base import Base
from elrahapi.utility.models import AdditionalModelFields


class Todo(AdditionalModelFields, Base):
    __tablename__ = "todos"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    is_done: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
