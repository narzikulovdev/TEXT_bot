from sqlalchemy import String, ForeignKey, Integer
from sqlalchemy.orm import relationship, Mapped, mapped_column
from database.base import Base

class Test(Base):
    __tablename__ = "tests"

    title: Mapped[str] = mapped_column(String(255), nullable=False)
    category_id: Mapped[int] = mapped_column(ForeignKey("categories.id"), nullable=False)

    # Relationships
    category: Mapped["Category"] = relationship("Category", backref="tests")
    questions: Mapped[list["Question"]] = relationship("Question", backref="test", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Test(id={self.id}, title={self.title}, category_id={self.category_id})>"
