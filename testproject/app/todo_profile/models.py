from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.settings.database.base import Base, SoftDeleteMixin


class TodoProfile(SoftDeleteMixin, Base):
    __tablename__ = "todo_profiles"

    id: Mapped[int] = mapped_column(primary_key=True)
    content: Mapped[str] = mapped_column(nullable=False)
    todo_a_id: Mapped[int | None] = mapped_column(
        ForeignKey("todo_as.id"),
        unique=True,
        nullable=True,
    )
    todo_a: Mapped["TodoA | None"] = relationship(back_populates="profile")
