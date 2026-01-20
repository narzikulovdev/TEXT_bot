from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
from typing import List, Dict, Any

# Admin main panel
def get_admin_main_keyboard() -> ReplyKeyboardMarkup:
    """Main admin panel keyboard"""
    keyboard = [
        [KeyboardButton(text="📊 Статистика")],
        [KeyboardButton(text="📝 Управление тестами"), KeyboardButton(text="📂 Категории")],
        [KeyboardButton(text="👥 Управление пользователями"), KeyboardButton(text="📢 Рассылка")],
        [KeyboardButton(text="⬅️ Выйти из админ-панели")]
    ]
    return ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)

# Test management
def get_test_management_keyboard() -> InlineKeyboardMarkup:
    """Test management options"""
    builder = InlineKeyboardBuilder()

    builder.button(text="➕ Добавить тест", callback_data="add_test")
    builder.button(text="✏️ Редактировать тест", callback_data="edit_test")
    builder.button(text="🗑️ Удалить тест", callback_data="delete_test")
    builder.button(text="📋 Список тестов", callback_data="list_tests")
    builder.button(text="⬅️ Назад", callback_data="back_to_admin")

    builder.adjust(2)
    return builder.as_markup()

# Category management
def get_category_management_keyboard() -> InlineKeyboardMarkup:
    """Category management options"""
    builder = InlineKeyboardBuilder()

    builder.button(text="➕ Добавить категорию", callback_data="add_category")
    builder.button(text="✏️ Редактировать категорию", callback_data="edit_category")
    builder.button(text="🗑️ Удалить категорию", callback_data="delete_category")
    builder.button(text="📂 Список категорий", callback_data="list_categories")
    builder.button(text="⬅️ Назад", callback_data="back_to_admin")

    builder.adjust(2)
    return builder.as_markup()

# User management
def get_user_management_keyboard() -> InlineKeyboardMarkup:
    """User management options"""
    builder = InlineKeyboardBuilder()

    builder.button(text="🔍 Найти пользователя", callback_data="find_user")
    builder.button(text="🚫 Заблокировать", callback_data="block_user")
    builder.button(text="✅ Разблокировать", callback_data="unblock_user")
    builder.button(text="📋 Список пользователей", callback_data="list_users")
    builder.button(text="⬅️ Назад", callback_data="back_to_admin")

    builder.adjust(2)
    return builder.as_markup()

# Mailing options
def get_mailing_keyboard() -> InlineKeyboardMarkup:
    """Mailing options"""
    builder = InlineKeyboardBuilder()

    builder.button(text="📝 Отправить текст", callback_data="send_text")
    builder.button(text="🖼️ Отправить с изображением", callback_data="send_with_image")
    builder.button(text="🔘 С кнопками", callback_data="send_with_buttons")
    builder.button(text="⬅️ Назад", callback_data="back_to_admin")

    builder.adjust(2)
    return builder.as_markup()

# Statistics options
def get_statistics_keyboard() -> InlineKeyboardMarkup:
    """Statistics options"""
    builder = InlineKeyboardBuilder()

    builder.button(text="👥 Пользователи", callback_data="stats_users")
    builder.button(text="📊 Тесты", callback_data="stats_tests")
    builder.button(text="📈 Активность", callback_data="stats_activity")
    builder.button(text="📋 Общая сводка", callback_data="stats_summary")
    builder.button(text="⬅️ Назад", callback_data="back_to_admin")

    builder.adjust(2)
    return builder.as_markup()

# Confirmation keyboard
def get_confirmation_keyboard(action: str, data: str) -> InlineKeyboardMarkup:
    """Confirmation dialog for destructive actions"""
    builder = InlineKeyboardBuilder()

    builder.button(text="✅ Подтвердить", callback_data=f"confirm_{action}_{data}")
    builder.button(text="❌ Отмена", callback_data="cancel")

    return builder.as_markup()

# Back to admin panel
def get_back_to_admin_keyboard() -> InlineKeyboardMarkup:
    """Back to admin panel button"""
    builder = InlineKeyboardBuilder()
    builder.button(text="⬅️ Назад в админ-панель", callback_data="back_to_admin")
    return builder.as_markup()

# Pagination keyboard
def get_pagination_keyboard(current_page: int, total_pages: int, prefix: str) -> InlineKeyboardMarkup:
    """Pagination controls"""
    builder = InlineKeyboardBuilder()

    if current_page > 1:
        builder.button(text="⬅️ Предыдущая", callback_data=f"{prefix}_page_{current_page - 1}")

    builder.button(text=f"{current_page}/{total_pages}", callback_data="current_page")

    if current_page < total_pages:
        builder.button(text="Следующая ➡️", callback_data=f"{prefix}_page_{current_page + 1}")

    return builder.as_markup()
