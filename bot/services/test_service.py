from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_
from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta

from models.test import Test
from models.category import Category
from models.question import Question
from models.answer import Answer
from models.test_result import TestResult
from utils.helpers import get_date_range, validate_question_count, validate_answer_count
from utils.logger import bot_logger

class TestService:
    """Service for test-related operations"""

    @staticmethod
    async def get_categories(session: AsyncSession) -> List[Category]:
        """Get all categories"""
        result = await session.execute(select(Category).order_by(Category.name))
        return result.scalars().all()

    @staticmethod
    async def get_category_by_id(session: AsyncSession, category_id: int) -> Optional[Category]:
        """Get category by ID"""
        return await session.get(Category, category_id)

    @staticmethod
    async def create_category(session: AsyncSession, name: str) -> Category:
        """Create new category"""
        category = Category(name=name)
        session.add(category)
        await session.commit()
        await session.refresh(category)
        bot_logger.info(f"Created new category: {category}")
        return category

    @staticmethod
    async def update_category(session: AsyncSession, category_id: int, name: str) -> bool:
        """Update category name"""
        category = await TestService.get_category_by_id(session, category_id)
        if not category:
            return False

        category.name = name
        await session.commit()
        bot_logger.info(f"Updated category {category_id}: {name}")
        return True

    @staticmethod
    async def delete_category(session: AsyncSession, category_id: int) -> bool:
        """Delete category"""
        category = await TestService.get_category_by_id(session, category_id)
        if not category:
            return False

        await session.delete(category)
        await session.commit()
        bot_logger.info(f"Deleted category {category_id}")
        return True

    @staticmethod
    async def get_tests_by_category(session: AsyncSession, category_id: int) -> List[Test]:
        """Get all tests in a category"""
        result = await session.execute(
            select(Test).where(Test.category_id == category_id).order_by(Test.title)
        )
        return result.scalars().all()

    @staticmethod
    async def get_test_by_id(session: AsyncSession, test_id: int) -> Optional[Test]:
        """Get test by ID with all related data"""
        result = await session.execute(
            select(Test).where(Test.id == test_id)
        )
        test = result.scalar_one_or_none()

        if test:
            # Load questions and answers
            await session.refresh(test, ['questions'])
            for question in test.questions:
                await session.refresh(question, ['answers'])

        return test

    @staticmethod
    async def create_test(session: AsyncSession, title: str, category_id: int,
                         questions_data: List[Dict[str, Any]]) -> Optional[Test]:
        """Create new test with questions and answers"""
        if not validate_question_count(questions_data):
            return None

        # Verify category exists
        category = await TestService.get_category_by_id(session, category_id)
        if not category:
            return None

        test = Test(title=title, category_id=category_id)
        session.add(test)
        await session.flush()  # Get test ID

        # Create questions and answers
        for q_data in questions_data:
            if not validate_answer_count(q_data['answers']):
                await session.rollback()
                return None

            question = Question(
                test_id=test.id,
                text=q_data['text'],
                image=q_data.get('image')
            )
            session.add(question)
            await session.flush()  # Get question ID

            # Create answers
            correct_count = 0
            for a_data in q_data['answers']:
                if a_data.get('is_correct', False):
                    correct_count += 1

                answer = Answer(
                    question_id=question.id,
                    text=a_data['text'],
                    is_correct=a_data.get('is_correct', False)
                )
                session.add(answer)

            # Ensure exactly one correct answer per question
            if correct_count != 1:
                await session.rollback()
                return None

        await session.commit()
        await session.refresh(test)
        bot_logger.info(f"Created new test: {test.title} with {len(questions_data)} questions")
        return test

    @staticmethod
    async def update_test(session: AsyncSession, test_id: int, title: str = None,
                         questions_data: List[Dict[str, Any]] = None) -> bool:
        """Update test"""
        test = await TestService.get_test_by_id(session, test_id)
        if not test:
            return False

        if title:
            test.title = title

        if questions_data:
            if not validate_question_count(questions_data):
                return False

            # Delete existing questions and answers
            await session.execute(
                select(Question).where(Question.test_id == test_id)
            )
            questions = (await session.scalars(
                select(Question).where(Question.test_id == test_id)
            )).all()

            for question in questions:
                await session.delete(question)

            # Create new questions
            for q_data in questions_data:
                if not validate_answer_count(q_data['answers']):
                    await session.rollback()
                    return False

                question = Question(
                    test_id=test.id,
                    text=q_data['text'],
                    image=q_data.get('image')
                )
                session.add(question)
                await session.flush()

                correct_count = 0
                for a_data in q_data['answers']:
                    if a_data.get('is_correct', False):
                        correct_count += 1

                    answer = Answer(
                        question_id=question.id,
                        text=a_data['text'],
                        is_correct=a_data.get('is_correct', False)
                    )
                    session.add(answer)

                if correct_count != 1:
                    await session.rollback()
                    return False

        await session.commit()
        bot_logger.info(f"Updated test {test_id}")
        return True

    @staticmethod
    async def delete_test(session: AsyncSession, test_id: int) -> bool:
        """Delete test"""
        test = await TestService.get_test_by_id(session, test_id)
        if not test:
            return False

        await session.delete(test)
        await session.commit()
        bot_logger.info(f"Deleted test {test_id}")
        return True

    @staticmethod
    async def save_test_result(session: AsyncSession, user_id: int, test_id: int,
                              score: int) -> TestResult:
        """Save test result"""
        result = TestResult(
            user_id=user_id,
            test_id=test_id,
            score=score
        )
        session.add(result)
        await session.commit()
        await session.refresh(result)
        bot_logger.info(f"Saved test result: user {user_id}, test {test_id}, score {score}%")
        return result

    @staticmethod
    async def get_test_statistics(session: AsyncSession, period: str = "month") -> Dict[str, Any]:
        """Get test completion statistics"""
        start_date, end_date = get_date_range(period)

        # Total completions
        result = await session.execute(
            select(func.count(TestResult.id))
            .where(TestResult.created_at.between(start_date, end_date))
        )
        total_completions = result.scalar()

        # Average score
        result = await session.execute(
            select(func.avg(TestResult.score))
            .where(TestResult.created_at.between(start_date, end_date))
        )
        avg_score = result.scalar() or 0

        # Tests by category
        result = await session.execute(
            select(
                Category.name,
                func.count(TestResult.id)
            )
            .join(Test, Test.id == TestResult.test_id)
            .join(Category, Category.id == Test.category_id)
            .where(TestResult.created_at.between(start_date, end_date))
            .group_by(Category.name)
        )
        category_stats = result.all()

        return {
            "total_completions": total_completions,
            "average_score": round(avg_score, 1),
            "category_stats": [{"category": cat, "count": count} for cat, count in category_stats]
        }
