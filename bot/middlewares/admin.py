from aiogram import BaseMiddleware
from aiogram.types import Message, CallbackQuery
from typing import Dict, Any, Callable, Awaitable
from config import config
from utils.logger import bot_logger

class AdminMiddleware(BaseMiddleware):
    """Middleware to check admin permissions"""

    async def __call__(
        self,
        handler: Callable[[Message | CallbackQuery, Dict[str, Any]], Awaitable[Any]],
        event: Message | CallbackQuery,
        data: Dict[str, Any]
    ) -> Any:
        # Get user ID
        user_id = event.from_user.id

        # Check if user is admin
        if user_id not in config.ADMIN_IDS:
            if isinstance(event, Message):
                await event.answer(
                    "🚫 У вас нет прав администратора для выполнения этой команды."
                )
            elif isinstance(event, CallbackQuery):
                await event.answer(
                    "🚫 У вас нет прав администратора для выполнения этой команды.",
                    show_alert=True
                )
            bot_logger.warning(f"Non-admin user {user_id} tried to access admin functions")
            return

        # User is admin, continue to handler
        bot_logger.info(f"Admin {user_id} accessed admin function")
        return await handler(event, data)
