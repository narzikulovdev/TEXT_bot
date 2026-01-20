from aiogram import Router, F
from aiogram.types import CallbackQuery

from keyboards.admin import get_statistics_keyboard, get_back_to_admin_keyboard
from services.stats_service import StatsService
from database.session import get_db
from utils.logger import bot_logger

router = Router()

@router.callback_query(F.data == "stats_users")
async def show_user_stats(callback: CallbackQuery):
    """Show user statistics"""
    async for session in get_db():
        user_stats = await StatsService.get_user_stats(session)

        text = f"""
👥 СТАТИСТИКА ПОЛЬЗОВАТЕЛЕЙ

Всего пользователей: {user_stats.get('total', 0)}
Заблокированных: {user_stats.get('blocked', 0)}

Новые пользователи:
• За неделю: {user_stats.get('new_week', 0)}
• За месяц: {user_stats.get('new_month', 0)}

Активные пользователи:
• За неделю: {user_stats.get('active_week', 0)}
• За месяц: {user_stats.get('active_month', 0)}
"""

        await callback.message.edit_text(
            text.strip(),
            reply_markup=get_back_to_admin_keyboard()
        )

    bot_logger.info(f"Admin {callback.from_user.id} viewed user stats")

@router.callback_query(F.data == "stats_tests")
async def show_test_stats(callback: CallbackQuery):
    """Show test statistics"""
    async for session in get_db():
        test_stats = await TestService.get_test_statistics(session, "month")

        text = f"""
📝 СТАТИСТИКА ТЕСТОВ (за месяц)

Пройдено тестов: {test_stats.get('total_completions', 0)}
Средний балл: {test_stats.get('average_score', 0)}%

По категориям:
"""

        for cat_stat in test_stats.get('category_stats', []):
            text += f"• {cat_stat['category']}: {cat_stat['count']} тестов\n"

        await callback.message.edit_text(
            text.strip(),
            reply_markup=get_back_to_admin_keyboard()
        )

    bot_logger.info(f"Admin {callback.from_user.id} viewed test stats")

@router.callback_query(F.data == "stats_activity")
async def show_activity_stats(callback: CallbackQuery):
    """Show activity statistics"""
    async for session in get_db():
        activity_stats = await StatsService.get_activity_stats(session)

        text = "📈 АКТИВНОСТЬ ЗА НЕДЕЛЮ\n\n"

        for day_stat in activity_stats.get('daily_activity', [])[:7]:
            date_str = day_stat['date']
            active_users = day_stat['active_users']
            completions = day_stat['completions']
            text += f"{date_str}: {active_users} активных, {completions} тестов\n"

        await callback.message.edit_text(
            text.strip(),
            reply_markup=get_back_to_admin_keyboard()
        )

    bot_logger.info(f"Admin {callback.from_user.id} viewed activity stats")

@router.callback_query(F.data == "stats_summary")
async def show_summary_stats(callback: CallbackQuery):
    """Show summary statistics"""
    async for session in get_db():
        report = await StatsService.get_summary_report(session)

        await callback.message.edit_text(
            report,
            reply_markup=get_back_to_admin_keyboard()
        )

    bot_logger.info(f"Admin {callback.from_user.id} viewed summary stats")
