from aiogram import Router, F
from aiogram.types import CallbackQuery

from keyboards.admin import get_user_management_keyboard, get_back_to_admin_keyboard

router = Router()

@router.callback_query(F.data == "find_user")
async def find_user_start(callback: CallbackQuery):
    """Start finding user"""
    await callback.message.edit_text(
        "🔍 Отправьте номер телефона пользователя для поиска:",
        reply_markup=get_back_to_admin_keyboard()
    )

@router.callback_query(F.data == "block_user")
async def block_user_start(callback: CallbackQuery):
    """Start blocking user"""
    await callback.message.edit_text(
        "🚫 Отправьте номер телефона пользователя для блокировки:",
        reply_markup=get_back_to_admin_keyboard()
    )

@router.callback_query(F.data == "unblock_user")
async def unblock_user_start(callback: CallbackQuery):
    """Start unblocking user"""
    await callback.message.edit_text(
        "✅ Отправьте номер телефона пользователя для разблокировки:",
        reply_markup=get_back_to_admin_keyboard()
    )

@router.callback_query(F.data == "list_users")
async def list_users(callback: CallbackQuery):
    """Show users list"""
    await callback.message.edit_text(
        "👥 Функция просмотра списка пользователей находится в разработке.",
        reply_markup=get_back_to_admin_keyboard()
    )
