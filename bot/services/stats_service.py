from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_
from typing import Dict, Any
from datetime import datetime, timedelta

from models.user import User
from models.test_result import TestResult
from models.test import Test
from models.category import Category
from services.user_service import UserService
from services.test_service import TestService
from utils.helpers import get_date_range
from utils.logger import bot_logger

class StatsService:
    """Service for statistics operations"""

    @staticmethod
    async def get_general_stats(session: AsyncSession) -> Dict[str, Any]:
        """Get general bot statistics"""
        # User statistics
        total_users = await UserService.get_users_count(session)
        active_users_week = await UserService.get_active_users_count(session, "week")
        active_users_month = await UserService.get_active_users_count(session, "month")
        new_users_week = await UserService.get_new_users_count(session, "week")
        new_users_month = await UserService.get_new_users_count(session, "month")

        # Test statistics
        test_stats_week = await TestService.get_test_statistics(session, "week")
        test_stats_month = await TestService.get_test_statistics(session, "month")

        # Category and test counts
        result = await session.execute(select(func.count(Category.id)))
        total_categories = result.scalar()

        result = await session.execute(select(func.count(Test.id)))
        total_tests = result.scalar()

        return {
            "users": {
                "total": total_users,
                "active_week": active_users_week,
                "active_month": active_users_month,
                "new_week": new_users_week,
                "new_month": new_users_month
            },
            "tests": {
                "total_tests": total_tests,
                "total_categories": total_categories,
                "completions_week": test_stats_week["total_completions"],
                "completions_month": test_stats_month["total_completions"],
                "avg_score_week": test_stats_week["average_score"],
                "avg_score_month": test_stats_month["average_score"]
            }
        }

    @staticmethod
    async def get_user_stats(session: AsyncSession) -> Dict[str, Any]:
        """Get detailed user statistics"""
        stats = await StatsService.get_general_stats(session)

        # Additional user metrics
        result = await session.execute(
            select(func.count(User.id)).where(User.is_blocked == True)
        )
        blocked_users = result.scalar()

        # User registration trends (last 30 days)
        thirty_days_ago = datetime.now() - timedelta(days=30)
        result = await session.execute(
            select(
                func.date(User.created_at),
                func.count(User.id)
            )
            .where(User.created_at >= thirty_days_ago)
            .group_by(func.date(User.created_at))
            .order_by(func.date(User.created_at))
        )
        registration_trends = result.all()

        return {
            **stats["users"],
            "blocked": blocked_users,
            "registration_trends": [
                {"date": str(date), "count": count}
                for date, count in registration_trends
            ]
        }

    @staticmethod
    async def get_test_stats(session: AsyncSession) -> Dict[str, Any]:
        """Get detailed test statistics"""
        stats = await StatsService.get_general_stats(session)

        # Test completion trends
        thirty_days_ago = datetime.now() - timedelta(days=30)
        result = await session.execute(
            select(
                func.date(TestResult.created_at),
                func.count(TestResult.id)
            )
            .where(TestResult.created_at >= thirty_days_ago)
            .group_by(func.date(TestResult.created_at))
            .order_by(func.date(TestResult.created_at))
        )
        completion_trends = result.all()

        # Popular tests
        result = await session.execute(
            select(
                Test.title,
                func.count(TestResult.id)
            )
            .join(TestResult, Test.id == TestResult.test_id)
            .group_by(Test.title)
            .order_by(func.count(TestResult.id).desc())
            .limit(10)
        )
        popular_tests = result.all()

        # Score distribution
        result = await session.execute(
            select(
                func.floor(TestResult.score / 10) * 10,
                func.count(TestResult.id)
            )
            .group_by(func.floor(TestResult.score / 10))
            .order_by(func.floor(TestResult.score / 10))
        )
        score_distribution = result.all()

        return {
            **stats["tests"],
            "completion_trends": [
                {"date": str(date), "count": count}
                for date, count in completion_trends
            ],
            "popular_tests": [
                {"title": title, "count": count}
                for title, count in popular_tests
            ],
            "score_distribution": [
                {"range": f"{score}-{score+9}%", "count": count}
                for score, count in score_distribution
            ]
        }

    @staticmethod
    async def get_activity_stats(session: AsyncSession) -> Dict[str, Any]:
        """Get activity statistics"""
        now = datetime.now()

        # Daily activity for last 7 days
        daily_stats = []
        for i in range(7):
            date = (now - timedelta(days=i)).date()
            start_of_day = datetime.combine(date, datetime.min.time())
            end_of_day = datetime.combine(date, datetime.max.time())

            # User activity (test completions)
            result = await session.execute(
                select(func.count(func.distinct(TestResult.user_id)))
                .where(TestResult.created_at.between(start_of_day, end_of_day))
            )
            active_users = result.scalar()

            # Test completions
            result = await session.execute(
                select(func.count(TestResult.id))
                .where(TestResult.created_at.between(start_of_day, end_of_day))
            )
            completions = result.scalar()

            daily_stats.append({
                "date": str(date),
                "active_users": active_users,
                "completions": completions
            })

        # Hourly activity for today
        today = now.date()
        start_of_today = datetime.combine(today, datetime.min.time())
        hourly_stats = []

        for hour in range(24):
            start_hour = start_of_today + timedelta(hours=hour)
            end_hour = start_hour + timedelta(hours=1)

            result = await session.execute(
                select(func.count(TestResult.id))
                .where(TestResult.created_at.between(start_hour, end_hour))
            )
            completions = result.scalar()

            hourly_stats.append({
                "hour": hour,
                "completions": completions
            })

        return {
            "daily_activity": daily_stats,
            "hourly_activity": hourly_stats
        }

    @staticmethod
    async def get_summary_report(session: AsyncSession) -> str:
        """Generate summary statistics report"""
        stats = await StatsService.get_general_stats(session)

        report = f"""
📊 ОБЩАЯ СТАТИСТИКА БОТА

👥 ПОЛЬЗОВАТЕЛИ:
• Всего пользователей: {stats['users']['total']}
• Новых за неделю: {stats['users']['new_week']}
• Новых за месяц: {stats['users']['new_month']}
• Активных за неделю: {stats['users']['active_week']}
• Активных за месяц: {stats['users']['active_month']}

📝 ТЕСТЫ:
• Всего категорий: {stats['tests']['total_categories']}
• Всего тестов: {stats['tests']['total_tests']}
• Пройдено тестов за неделю: {stats['tests']['completions_week']}
• Пройдено тестов за месяц: {stats['tests']['completions_month']}
• Средний балл за неделю: {stats['tests']['avg_score_week']}%
• Средний балл за месяц: {stats['tests']['avg_score_month']}%
"""

        return report.strip()
