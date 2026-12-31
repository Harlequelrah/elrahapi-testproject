from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.settings.database.base import Base, SoftDeleteMixin


class TodoA(SoftDeleteMixin, Base):
    __tablename__ = "todo_as"

    id: Mapped[int] = mapped_column(primary_key=True)
    content: Mapped[str] = mapped_column(nullable=False)
    todos: Mapped[list["TodoB"]] = relationship(
        back_populates="todo_a",
        lazy="selectin",
    )
    profile: Mapped["TodoProfile | None"] = relationship(
        back_populates="todo_a",
        uselist=False,
        lazy="joined",
    )
