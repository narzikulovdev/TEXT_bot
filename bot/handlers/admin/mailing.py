from aiogram import Router, F
from aiogram.types import CallbackQuery, Message

from keyboards.admin import get_mailing_keyboard, get_back_to_admin_keyboard
from services.mailing_service import MailingService
from database.session import get_db
from utils.logger import bot_logger

router = Router()

@router.callback_query(F.data == "send_text")
async def send_text_start(callback: CallbackQuery):
    """Start sending text message"""
    await callback.message.edit_text(
        "📝 Отправьте текст сообщения для рассылки:",
        reply_markup=get_back_to_admin_keyboard()
    )
    # Note: This would need FSM state management for proper implementation

@router.callback_query(F.data == "send_with_image")
async def send_with_image_start(callback: CallbackQuery):
    """Start sending message with image"""
    await callback.message.edit_text(
        "🖼️ Отправьте изображение с подписью для рассылки:",
        reply_markup=get_back_to_admin_keyboard()
    )

@router.callback_query(F.data == "send_with_buttons")
async def send_with_buttons_start(callback: CallbackQuery):
    """Start sending message with buttons"""
    await callback.message.edit_text(
        "🔘 Функция отправки с кнопками находится в разработке.",
        reply_markup=get_back_to_admin_keyboard()
    )
