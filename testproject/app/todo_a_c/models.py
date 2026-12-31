from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column

from app.settings.database.base import Base, SoftDeleteMixin


class TodoAC(SoftDeleteMixin, Base):
    __tablename__ = "todo_a_cs"

    id: Mapped[int] = mapped_column(primary_key=True)
    todo_a_id: Mapped[int] = mapped_column(ForeignKey("todo_as.id"), nullable=False)
    todo_c_id: Mapped[int] = mapped_column(ForeignKey("todo_cs.id"), nullable=False)
