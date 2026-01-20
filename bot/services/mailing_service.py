from aiogram import Bot
from aiogram.types import Message, InlineKeyboardMarkup
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List, Optional, Dict, Any
from datetime import datetime

from models.user import User
from utils.logger import bot_logger

class MailingService:
    """Service for sending mass messages to users"""

    @staticmethod
    async def get_all_active_users(session: AsyncSession) -> List[User]:
        """Get all non-blocked users"""
        result = await session.execute(
            select(User).where(User.is_blocked == False)
        )
        return result.scalars().all()

    @staticmethod
    async def send_text_message(bot: Bot, user_ids: List[int], text: str) -> Dict[str, int]:
        """Send text message to multiple users"""
        success_count = 0
        fail_count = 0

        for user_id in user_ids:
            try:
                await bot.send_message(chat_id=user_id, text=text)
                success_count += 1
            except Exception as e:
                bot_logger.error(f"Failed to send message to user {user_id}: {e}")
                fail_count += 1

        bot_logger.info(f"Mailing completed: {success_count} success, {fail_count} failed")
        return {"success": success_count, "failed": fail_count}

    @staticmethod
    async def send_message_with_image(
        bot: Bot,
        user_ids: List[int],
        image_url: str,
        caption: Optional[str] = None,
        reply_markup: Optional[InlineKeyboardMarkup] = None
    ) -> Dict[str, int]:
        """Send message with image to multiple users"""
        success_count = 0
        fail_count = 0

        for user_id in user_ids:
            try:
                if image_url.startswith('http'):
                    await bot.send_photo(
                        chat_id=user_id,
                        photo=image_url,
                        caption=caption,
                        reply_markup=reply_markup
                    )
                else:
                    # Local file path
                    with open(image_url, 'rb') as photo:
                        await bot.send_photo(
                            chat_id=user_id,
                            photo=photo,
                            caption=caption,
                            reply_markup=reply_markup
                        )
                success_count += 1
            except Exception as e:
                bot_logger.error(f"Failed to send image to user {user_id}: {e}")
                fail_count += 1

        bot_logger.info(f"Image mailing completed: {success_count} success, {fail_count} failed")
        return {"success": success_count, "failed": fail_count}

    @staticmethod
    async def send_broadcast(
        bot: Bot,
        session: AsyncSession,
        text: Optional[str] = None,
        image_url: Optional[str] = None,
        reply_markup: Optional[InlineKeyboardMarkup] = None
    ) -> Dict[str, int]:
        """Send broadcast message to all active users"""
        users = await MailingService.get_all_active_users(session)
        user_ids = [user.telegram_id for user in users]

        if not user_ids:
            bot_logger.warning("No active users found for broadcast")
            return {"success": 0, "failed": 0}

        bot_logger.info(f"Starting broadcast to {len(user_ids)} users")

        if image_url:
            return await MailingService.send_message_with_image(
                bot=bot,
                user_ids=user_ids,
                image_url=image_url,
                caption=text,
                reply_markup=reply_markup
            )
        elif text:
            return await MailingService.send_text_message(
                bot=bot,
                user_ids=user_ids,
                text=text
            )
        else:
            bot_logger.error("No content provided for broadcast")
            return {"success": 0, "failed": 0}

    @staticmethod
    async def send_test_completion_notification(
        bot: Bot,
        admin_ids: List[int],
        user_info: Dict[str, Any],
        test_info: Dict[str, Any],
        score: int
    ) -> None:
        """Send notification to admins about test completion"""
        message = f"""
🎯 ЗАВЕРШЕН ТЕСТ

👤 Пользователь:
• ФИО: {user_info['full_name']}
• Телефон: {user_info['phone']}
• ID: {user_info['telegram_id']}

📝 Тест:
• Название: {test_info['title']}
• Категория: {test_info['category_name']}
• Результат: {score}%

⏰ Время: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
"""

        for admin_id in admin_ids:
            try:
                await bot.send_message(chat_id=admin_id, text=message.strip())
                bot_logger.info(f"Sent test completion notification to admin {admin_id}")
            except Exception as e:
                bot_logger.error(f"Failed to send notification to admin {admin_id}: {e}")

    @staticmethod
    async def send_user_blocked_notification(
        bot: Bot,
        admin_ids: List[int],
        user: User,
        blocked: bool
    ) -> None:
        """Send notification about user block/unblock"""
        action = "ЗАБЛОКИРОВАН" if blocked else "РАЗБЛОКИРОВАН"
        message = f"""
{'🚫' if blocked else '✅'} ПОЛЬЗОВАТЕЛЬ {action}

👤 Пользователь:
• ФИО: {user.full_name}
• Телефон: {user.phone}
• ID: {user.telegram_id}

⏰ Время: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
"""

        for admin_id in admin_ids:
            try:
                await bot.send_message(chat_id=admin_id, text=message.strip())
                bot_logger.info(f"Sent user {action.lower()} notification to admin {admin_id}")
            except Exception as e:
                bot_logger.error(f"Failed to send notification to admin {admin_id}: {e}")
