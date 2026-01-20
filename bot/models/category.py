from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column
from database.base import Base

class Category(Base):
    __tablename__ = "categories"

    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)

    def __repr__(self):
        return f"<Category(id={self.id}, name={self.name})>"
