from aiogram import Router, F
from aiogram.types import Message
from aiogram.fsm.context import FSMContext

from keyboards.user import get_main_menu_keyboard
from services.user_service import UserService
from database.session import get_db
from utils.logger import bot_logger

router = Router()

@router.message(F.text == "/start")
async def cmd_start(message: Message, state: FSMContext):
    """Handle /start command"""
    user_id = message.from_user.id

    # Clear any existing state
    await state.clear()

    async for session in get_db():
        user = await UserService.get_user_by_telegram_id(session, user_id)

        if user:
            # User is registered, show main menu
            await message.answer(
                f"👋 Добро пожаловать обратно, {user.full_name}!\n\n"
                "Выберите действие:",
                reply_markup=get_main_menu_keyboard()
            )
            bot_logger.info(f"Registered user {user_id} started bot")
        else:
            # User not registered, registration will be handled by middleware
            await message.answer(
                "👋 Добро пожаловать!\n\n"
                "Для использования бота необходимо пройти регистрацию."
            )
            bot_logger.info(f"Unregistered user {user_id} started bot")
