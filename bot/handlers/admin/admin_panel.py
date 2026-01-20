from aiogram import Router, F
from aiogram.types import Message, CallbackQuery

from keyboards.admin import get_admin_main_keyboard, get_test_management_keyboard, get_category_management_keyboard, get_user_management_keyboard, get_mailing_keyboard, get_statistics_keyboard, get_back_to_admin_keyboard
from keyboards.user import get_main_menu_keyboard
from services.stats_service import StatsService
from database.session import get_db
from utils.logger import bot_logger

router = Router()

@router.message(F.text == "⬅️ Выйти из админ-панели")
async def exit_admin_panel(message: Message):
    """Exit admin panel and return to main menu"""
    await message.answer(
        "✅ Вы вышли из админ-панели.\n\nВыберите действие:",
        reply_markup=get_main_menu_keyboard()
    )
    bot_logger.info(f"Admin {message.from_user.id} exited admin panel")

@router.callback_query(F.data == "back_to_admin")
async def back_to_admin_panel(callback: CallbackQuery):
    """Return to admin main panel"""
    await callback.message.edit_text(
        "🔧 Админ-панель:",
        reply_markup=get_admin_main_keyboard()
    )

@router.message(F.text == "📝 Управление тестами")
async def test_management(message: Message):
    """Show test management options"""
    await message.answer(
        "📝 Управление тестами:",
        reply_markup=get_test_management_keyboard()
    )

@router.callback_query(F.data == "admin_tests")
async def admin_tests_callback(callback: CallbackQuery):
    """Handle admin tests callback"""
    await callback.message.edit_text(
        "📝 Управление тестами:",
        reply_markup=get_test_management_keyboard()
    )

@router.message(F.text == "📂 Категории")
async def category_management(message: Message):
    """Show category management options"""
    await message.answer(
        "📂 Управление категориями:",
        reply_markup=get_category_management_keyboard()
    )

@router.callback_query(F.data == "admin_categories")
async def admin_categories_callback(callback: CallbackQuery):
    """Handle admin categories callback"""
    await callback.message.edit_text(
        "📂 Управление категориями:",
        reply_markup=get_category_management_keyboard()
    )

@router.message(F.text == "👥 Управление пользователями")
async def user_management(message: Message):
    """Show user management options"""
    await message.answer(
        "👥 Управление пользователями:",
        reply_markup=get_user_management_keyboard()
    )

@router.callback_query(F.data == "admin_users")
async def admin_users_callback(callback: CallbackQuery):
    """Handle admin users callback"""
    await callback.message.edit_text(
        "👥 Управление пользователями:",
        reply_markup=get_user_management_keyboard()
    )

@router.message(F.text == "📢 Рассылка")
async def mailing_management(message: Message):
    """Show mailing options"""
    await message.answer(
        "📢 Рассылка сообщений:",
        reply_markup=get_mailing_keyboard()
    )

@router.callback_query(F.data == "admin_mailing")
async def admin_mailing_callback(callback: CallbackQuery):
    """Handle admin mailing callback"""
    await callback.message.edit_text(
        "📢 Рассылка сообщений:",
        reply_markup=get_mailing_keyboard()
    )

@router.message(F.text == "📊 Статистика")
async def show_statistics(message: Message):
    """Show statistics overview"""
    async for session in get_db():
        report = await StatsService.get_summary_report(session)

        await message.answer(
            report,
            reply_markup=get_back_to_admin_keyboard()
        )

    bot_logger.info(f"Admin {message.from_user.id} viewed statistics")

@router.callback_query(F.data == "admin_stats")
async def admin_stats_callback(callback: CallbackQuery):
    """Handle admin stats callback"""
    await callback.message.edit_text(
        "📊 Выберите тип статистики:",
        reply_markup=get_statistics_keyboard()
    )
