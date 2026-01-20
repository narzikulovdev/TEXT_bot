from sqlalchemy import ForeignKey, Integer, DateTime, func
from sqlalchemy.orm import relationship, Mapped, mapped_column
from database.base import Base

class TestResult(Base):
    __tablename__ = "test_results"

    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    test_id: Mapped[int] = mapped_column(ForeignKey("tests.id"), nullable=False)
    score: Mapped[int] = mapped_column(Integer, nullable=False)  # Percentage score
    created_at: Mapped[DateTime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    user: Mapped["User"] = relationship("User", backref="test_results")
    test: Mapped["Test"] = relationship("Test", backref="results")

    def __repr__(self):
        return f"<TestResult(id={self.id}, user_id={self.user_id}, test_id={self.test_id}, score={self.score}%)>"
