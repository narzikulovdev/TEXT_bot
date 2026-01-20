from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta

from models.user import User
from models.test_result import TestResult
from utils.helpers import get_date_range, format_phone_number
from utils.logger import bot_logger

class UserService:
    """Service for user-related operations"""

    @staticmethod
    async def get_user_by_telegram_id(session: AsyncSession, telegram_id: int) -> Optional[User]:
        """Get user by telegram ID"""
        result = await session.execute(select(User).where(User.telegram_id == telegram_id))
        return result.scalar_one_or_none()

    @staticmethod
    async def create_user(session: AsyncSession, telegram_id: int, full_name: str, phone: str) -> User:
        """Create new user"""
        user = User(
            telegram_id=telegram_id,
            full_name=full_name,
            phone=format_phone_number(phone)
        )
        session.add(user)
        await session.commit()
        await session.refresh(user)
        bot_logger.info(f"Created new user: {user}")
        return user

    @staticmethod
    async def update_user_block_status(session: AsyncSession, telegram_id: int, is_blocked: bool) -> bool:
        """Update user block status"""
        user = await UserService.get_user_by_telegram_id(session, telegram_id)
        if not user:
            return False

        user.is_blocked = is_blocked
        await session.commit()
        bot_logger.info(f"User {telegram_id} block status updated to {is_blocked}")
        return True

    @staticmethod
    async def get_all_users(session: AsyncSession, skip: int = 0, limit: int = 50) -> List[User]:
        """Get all users with pagination"""
        result = await session.execute(
            select(User).offset(skip).limit(limit).order_by(User.created_at.desc())
        )
        return result.scalars().all()

    @staticmethod
    async def search_users_by_phone(session: AsyncSession, phone: str) -> List[User]:
        """Search users by phone number"""
        result = await session.execute(
            select(User).where(User.phone.like(f"%{phone}%"))
        )
        return result.scalars().all()

    @staticmethod
    async def get_users_count(session: AsyncSession) -> int:
        """Get total users count"""
        result = await session.execute(select(func.count(User.id)))
        return result.scalar()

    @staticmethod
    async def get_active_users_count(session: AsyncSession, period: str = "week") -> int:
        """Get count of active users in specified period"""
        start_date, end_date = get_date_range(period)

        # Users who completed at least one test in the period
        result = await session.execute(
            select(func.count(func.distinct(TestResult.user_id)))
            .where(TestResult.created_at.between(start_date, end_date))
        )
        return result.scalar()

    @staticmethod
    async def get_new_users_count(session: AsyncSession, period: str = "week") -> int:
        """Get count of new users registered in specified period"""
        start_date, end_date = get_date_range(period)

        result = await session.execute(
            select(func.count(User.id))
            .where(User.created_at.between(start_date, end_date))
        )
        return result.scalar()

    @staticmethod
    async def get_user_statistics(session: AsyncSession, telegram_id: int) -> Dict[str, Any]:
        """Get statistics for specific user"""
        user = await UserService.get_user_by_telegram_id(session, telegram_id)
        if not user:
            return None

        # Count completed tests
        result = await session.execute(
            select(func.count(TestResult.id))
            .where(TestResult.user_id == user.id)
        )
        tests_completed = result.scalar()

        # Average score
        result = await session.execute(
            select(func.avg(TestResult.score))
            .where(TestResult.user_id == user.id)
        )
        avg_score = result.scalar() or 0

        # Last test date
        result = await session.execute(
            select(func.max(TestResult.created_at))
            .where(TestResult.user_id == user.id)
        )
        last_test_date = result.scalar()

        return {
            "user": user,
            "tests_completed": tests_completed,
            "average_score": round(avg_score, 1),
            "last_test_date": last_test_date
        }
