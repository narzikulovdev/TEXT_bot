from aiogram import BaseMiddleware
from aiogram.types import Message, CallbackQuery
from typing import Dict, Any, Callable, Awaitable
from sqlalchemy.ext.asyncio import AsyncSession
from database.session import get_db
from models.user import User
from keyboards.user import get_registration_keyboard
from utils.logger import bot_logger

class AuthMiddleware(BaseMiddleware):
    """Middleware to check user authentication and registration"""

    async def __call__(
        self,
        handler: Callable[[Message | CallbackQuery, Dict[str, Any]], Awaitable[Any]],
        event: Message | CallbackQuery,
        data: Dict[str, Any]
    ) -> Any:
        # Get user ID
        user_id = event.from_user.id

        # Get database session
        async for session in get_db():
            # Check if user exists and is registered
            user = await session.get(User, user_id)  # telegram_id is the primary key

            if not user:
                # User not registered, redirect to registration
                if isinstance(event, Message):
                    await event.answer(
                        "👋 Добро пожаловать!\n\n"
                        "Для использования бота необходимо пройти регистрацию.\n"
                        "Пожалуйста, поделитесь своим контактом:",
                        reply_markup=get_registration_keyboard()
                    )
                elif isinstance(event, CallbackQuery):
                    await event.message.edit_text(
                        "👋 Добро пожаловать!\n\n"
                        "Для использования бота необходимо пройти регистрацию.\n"
                        "Пожалуйста, поделитесь своим контактом:",
                        reply_markup=get_registration_keyboard()
                    )
                bot_logger.info(f"Unregistered user {user_id} tried to access bot")
                return

            # Check if user is blocked
            if user.is_blocked:
                if isinstance(event, Message):
                    await event.answer(
                        "🚫 Ваш аккаунт заблокирован.\n"
                        "Обратитесь в поддержку для получения дополнительной информации."
                    )
                elif isinstance(event, CallbackQuery):
                    await event.answer("🚫 Ваш аккаунт заблокирован.", show_alert=True)
                bot_logger.warning(f"Blocked user {user_id} tried to access bot")
                return

            # User is authenticated and not blocked, add to data
            data["user"] = user
            data["session"] = session

            # Continue to handler
            return await handler(event, data)
