from sqlalchemy import String, Boolean, ForeignKey
from sqlalchemy.orm import relationship, Mapped, mapped_column
from database.base import Base

class Answer(Base):
    __tablename__ = "answers"

    question_id: Mapped[int] = mapped_column(ForeignKey("questions.id"), nullable=False)
    text: Mapped[str] = mapped_column(String(500), nullable=False)
    is_correct: Mapped[bool] = mapped_column(Boolean, default=False)

    # Relationships
    question: Mapped["Question"] = relationship("Question", backref="answers_list")

    def __repr__(self):
        return f"<Answer(id={self.id}, question_id={self.question_id}, text={self.text[:30]}..., is_correct={self.is_correct})>"
