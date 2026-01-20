from aiogram import Router, F
from aiogram.types import CallbackQuery, Message
from aiogram.fsm.context import FSMContext

from states import AdminCategoryStates
from keyboards.admin import get_category_management_keyboard, get_confirmation_keyboard, get_back_to_admin_keyboard
from services.test_service import TestService
from database.session import get_db
from utils.logger import bot_logger

router = Router()

@router.callback_query(F.data == "add_category")
async def add_category_start(callback: CallbackQuery, state: FSMContext):
    """Start adding new category"""
    await state.set_state(AdminCategoryStates.waiting_for_category_name)
    await callback.message.edit_text(
        "📝 Введите название новой категории:",
        reply_markup=get_back_to_admin_keyboard()
    )
    bot_logger.info(f"Admin {callback.from_user.id} started adding category")

@router.message(AdminCategoryStates.waiting_for_category_name)
async def add_category_finish(message: Message, state: FSMContext):
    """Finish adding new category"""
    category_name = message.text.strip()

    if len(category_name) < 2:
        await message.answer("❌ Название категории должно содержать минимум 2 символа.")
        return

    async for session in get_db():
        category = await TestService.create_category(session, category_name)

        if category:
            await message.answer(
                f"✅ Категория '{category_name}' успешно создана!",
                reply_markup=get_category_management_keyboard()
            )
            bot_logger.info(f"Admin {message.from_user.id} created category '{category_name}'")
        else:
            await message.answer(
                "❌ Ошибка при создании категории. Возможно, категория с таким названием уже существует.",
                reply_markup=get_category_management_keyboard()
            )

    await state.clear()

@router.callback_query(F.data == "edit_category")
async def edit_category_start(callback: CallbackQuery):
    """Start editing category"""
    async for session in get_db():
        categories = await TestService.get_categories(session)

        if not categories:
            await callback.message.edit_text(
                "❌ Категорий пока нет.\nСоздайте хотя бы одну категорию.",
                reply_markup=get_category_management_keyboard()
            )
            return

        # Show categories list for selection
        text = "📝 Выберите категорию для редактирования:\n\n"
        for cat in categories:
            text += f"• {cat.name} (ID: {cat.id})\n"

        text += "\nОтправьте сообщение в формате: ID_новое_название\nПример: 1_Новое название категории"

        await callback.message.edit_text(
            text,
            reply_markup=get_back_to_admin_keyboard()
        )

    bot_logger.info(f"Admin {callback.from_user.id} started editing categories")

@router.callback_query(F.data == "delete_category")
async def delete_category_start(callback: CallbackQuery):
    """Start deleting category"""
    async for session in get_db():
        categories = await TestService.get_categories(session)

        if not categories:
            await callback.message.edit_text(
                "❌ Категорий пока нет.",
                reply_markup=get_category_management_keyboard()
            )
            return

        # Show categories list with delete buttons
        text = "🗑️ Выберите категорию для удаления:\n\n"
        keyboard_data = []

        for cat in categories:
            text += f"• {cat.name} (ID: {cat.id})\n"
            keyboard_data.append({
                "text": f"🗑️ {cat.name}",
                "callback_data": f"confirm_delete_category_{cat.id}"
            })

        # Create inline keyboard
        from aiogram.utils.keyboard import InlineKeyboardBuilder
        builder = InlineKeyboardBuilder()

        for item in keyboard_data:
            builder.button(text=item["text"], callback_data=item["callback_data"])

        builder.button(text="⬅️ Назад", callback_data="back_to_admin")
        builder.adjust(1)

        await callback.message.edit_text(
            text.strip(),
            reply_markup=builder.as_markup()
        )

    bot_logger.info(f"Admin {callback.from_user.id} started deleting categories")

@router.callback_query(F.data.startswith("confirm_delete_category_"))
async def confirm_delete_category(callback: CallbackQuery):
    """Confirm category deletion"""
    category_id = int(callback.data.split("_")[-1])

    async for session in get_db():
        category = await TestService.get_category_by_id(session, category_id)
        if not category:
            await callback.answer("❌ Категория не найдена")
            return

        await callback.message.edit_text(
            f"⚠️ Вы уверены, что хотите удалить категорию '{category.name}'?\n\n"
            "Это действие нельзя отменить!",
            reply_markup=get_confirmation_keyboard("delete_category", str(category_id))
        )

@router.callback_query(F.data.startswith("confirm_delete_category_"))
async def execute_delete_category(callback: CallbackQuery):
    """Execute category deletion"""
    data_parts = callback.data.split("_")
    if len(data_parts) < 4 or data_parts[1] != "delete":
        return

    category_id = data_parts[-1]

    async for session in get_db():
        success = await TestService.delete_category(session, int(category_id))

        if success:
            await callback.message.edit_text(
                "✅ Категория успешно удалена!",
                reply_markup=get_category_management_keyboard()
            )
            bot_logger.info(f"Admin {callback.from_user.id} deleted category {category_id}")
        else:
            await callback.message.edit_text(
                "❌ Ошибка при удалении категории.",
                reply_markup=get_category_management_keyboard()
            )

@router.callback_query(F.data == "list_categories")
async def list_categories(callback: CallbackQuery):
    """Show all categories"""
    async for session in get_db():
        categories = await TestService.get_categories(session)

        if not categories:
            await callback.message.edit_text(
                "📂 Категорий пока нет.",
                reply_markup=get_category_management_keyboard()
            )
            return

        text = "📂 Список категорий:\n\n"
        for cat in categories:
            text += f"• {cat.name} (ID: {cat.id})\n"

        await callback.message.edit_text(
            text.strip(),
            reply_markup=get_category_management_keyboard()
        )

    bot_logger.info(f"Admin {callback.from_user.id} listed categories")
