from aiogram import Router, F
from aiogram.types import CallbackQuery

from keyboards.admin import get_test_management_keyboard, get_back_to_admin_keyboard

router = Router()

@router.callback_query(F.data == "add_test")
async def add_test_start(callback: CallbackQuery):
    """Start adding new test"""
    await callback.message.edit_text(
        "📝 Функция создания тестов находится в разработке.\n\n"
        "Создание тестов включает:\n"
        "• Название теста\n"
        "• Выбор категории\n"
        "• Добавление вопросов\n"
        "• Настройка ответов",
        reply_markup=get_back_to_admin_keyboard()
    )

@router.callback_query(F.data == "edit_test")
async def edit_test_start(callback: CallbackQuery):
    """Start editing test"""
    await callback.message.edit_text(
        "✏️ Функция редактирования тестов находится в разработке.",
        reply_markup=get_back_to_admin_keyboard()
    )

@router.callback_query(F.data == "delete_test")
async def delete_test_start(callback: CallbackQuery):
    """Start deleting test"""
    await callback.message.edit_text(
        "🗑️ Функция удаления тестов находится в разработке.",
        reply_markup=get_back_to_admin_keyboard()
    )

@router.callback_query(F.data == "list_tests")
async def list_tests(callback: CallbackQuery):
    """Show tests list"""
    await callback.message.edit_text(
        "📋 Функция просмотра списка тестов находится в разработке.",
        reply_markup=get_back_to_admin_keyboard()
    )
