from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.settings.database.base import Base, SoftDeleteMixin
from app.settings.database.relations import todo_b_c_association


class TodoB(SoftDeleteMixin, Base):
    __tablename__ = "todo_bs"

    id: Mapped[int] = mapped_column(primary_key=True)
    content: Mapped[str] = mapped_column(nullable=False)
    todo_a_id: Mapped[int | None] = mapped_column(
        ForeignKey("todo_as.id"),
        nullable=True,
    )
    todo_a: Mapped["TodoA | None"] = relationship(
        back_populates="todos",
        lazy="joined",
    )
    todo_cs: Mapped[list["TodoC"]] = relationship(
        secondary=todo_b_c_association,
        back_populates="todo_bs",
        lazy="selectin",
    )
