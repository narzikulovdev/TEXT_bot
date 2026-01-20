from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

from states import TestTakingStates
from keyboards.user import get_main_menu_keyboard, get_categories_keyboard, get_support_keyboard
from keyboards.admin import get_admin_main_keyboard
from services.test_service import TestService
from services.user_service import UserService
from database.session import get_db
from config import config
from utils.logger import bot_logger

router = Router()

@router.message(F.text == "📝 Пройти тест")
async def cmd_take_test(message: Message, state: FSMContext):
    """Handle take test button"""
    async for session in get_db():
        categories = await TestService.get_categories(session)

        if not categories:
            await message.answer(
                "❌ К сожалению, тесты пока не доступны.\n"
                "Попробуйте позже или обратитесь в поддержку."
            )
            return

        categories_dict = [{"id": cat.id, "name": cat.name} for cat in categories]

        await state.set_state(TestTakingStates.choosing_category)
        await message.answer(
            "📂 Выберите категорию теста:",
            reply_markup=get_categories_keyboard(categories_dict)
        )

        bot_logger.info(f"User {message.from_user.id} started test selection")

@router.callback_query(F.data == "back_to_categories")
async def back_to_categories(callback: CallbackQuery, state: FSMContext):
    """Handle back to categories"""
    async for session in get_db():
        categories = await TestService.get_categories(session)
        categories_dict = [{"id": cat.id, "name": cat.name} for cat in categories]

        await state.set_state(TestTakingStates.choosing_category)
        await callback.message.edit_text(
            "📂 Выберите категорию теста:",
            reply_markup=get_categories_keyboard(categories_dict)
        )

@router.message(F.text == "📞 Поддержка")
async def cmd_support(message: Message):
    """Handle support button"""
    await message.answer(
        "📞 Свяжитесь с нами:\n\n"
        "Выберите способ связи:",
        reply_markup=get_support_keyboard()
    )

@router.callback_query(F.data == "call_support")
async def call_support(callback: CallbackQuery):
    """Handle call support button"""
    await callback.answer()
    await callback.message.edit_text(
        "📞 Позвонить в поддержку:\n\n"
        "☎️ +7 (XXX) XXX-XX-XX\n\n"  # Replace with actual number
        "🕐 Режим работы: Пн-Пт 9:00-18:00"
    )

@router.callback_query(F.data == "back_to_menu")
async def back_to_menu(callback: CallbackQuery):
    """Handle back to menu"""
    await callback.message.edit_text(
        "Выберите действие:",
        reply_markup=get_main_menu_keyboard()
    )

@router.message(F.text == "ℹ️ О боте")
async def cmd_about(message: Message):
    """Handle about bot button"""
    await message.answer(
        "ℹ️ О боте\n\n"
        "🤖 Этот бот предназначен для прохождения тестов.\n\n"
        "📚 Доступны различные категории тестов\n"
        "📊 После прохождения вы получаете результат\n"
        "👨‍💼 Администраторы могут управлять тестами и пользователями\n\n"
        "❓ Если возникли вопросы, обратитесь в поддержку."
    )

@router.message(F.text == "/admin")
async def cmd_admin(message: Message):
    """Handle admin command"""
    user_id = message.from_user.id

    if user_id not in config.ADMIN_IDS:
        await message.answer("🚫 У вас нет прав администратора.")
        return

    await message.answer(
        "🔧 Админ-панель:",
        reply_markup=get_admin_main_keyboard()
    )

    bot_logger.info(f"Admin {user_id} opened admin panel")

@router.callback_query(F.data == "main_menu")
async def main_menu_callback(callback: CallbackQuery, state: FSMContext):
    """Handle main menu callback"""
    await state.clear()
    await callback.message.edit_text(
        "Выберите действие:",
        reply_markup=get_main_menu_keyboard()
    )
