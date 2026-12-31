from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.settings.database.base import Base, SoftDeleteMixin
from app.settings.database.relations import todo_b_c_association


class TodoC(SoftDeleteMixin, Base):
    __tablename__ = "todo_cs"

    id: Mapped[int] = mapped_column(primary_key=True)
    content: Mapped[str] = mapped_column(nullable=False)
    todo_bs: Mapped[list["TodoB"]] = relationship(
        secondary=todo_b_c_association,
        back_populates="todo_cs",
        lazy="selectin",
    )
