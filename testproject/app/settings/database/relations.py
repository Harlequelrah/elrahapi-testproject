from sqlalchemy import Column, ForeignKey, Table

from app.settings.database.base import Base

todo_b_c_association = Table(
    "todo_b_c_association",
    Base.metadata,
    Column("todo_b_id", ForeignKey("todo_bs.id"), primary_key=True),
    Column("todo_c_id", ForeignKey("todo_cs.id"), primary_key=True),
)
