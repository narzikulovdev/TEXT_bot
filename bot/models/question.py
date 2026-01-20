from sqlalchemy import String, Text, ForeignKey
from sqlalchemy.orm import relationship, Mapped, mapped_column
from database.base import Base

class Question(Base):
    __tablename__ = "questions"

    test_id: Mapped[int] = mapped_column(ForeignKey("tests.id"), nullable=False)
    text: Mapped[str] = mapped_column(Text, nullable=False)
    image: Mapped[str] = mapped_column(String(500), nullable=True)  # URL or file path

    # Relationships
    test: Mapped["Test"] = relationship("Test", backref="questions_list")
    answers: Mapped[list["Answer"]] = relationship("Answer", backref="question", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Question(id={self.id}, test_id={self.test_id}, text={self.text[:50]}...)>"
