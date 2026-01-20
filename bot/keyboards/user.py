from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
from typing import List, Dict, Any

# Main menu keyboard
def get_main_menu_keyboard() -> ReplyKeyboardMarkup:
    """Main menu keyboard for users"""
    keyboard = [
        [KeyboardButton(text="📝 Пройти тест")],
        [KeyboardButton(text="📞 Поддержка"), KeyboardButton(text="ℹ️ О боте")]
    ]
    return ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)

# Registration keyboard
def get_registration_keyboard() -> ReplyKeyboardMarkup:
    """Keyboard for sharing contact during registration"""
    keyboard = [
        [KeyboardButton(text="📱 Поделиться контактом", request_contact=True)]
    ]
    return ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True, one_time_keyboard=True)

# Categories selection
def get_categories_keyboard(categories: List[Dict[str, Any]]) -> InlineKeyboardMarkup:
    """Inline keyboard for category selection"""
    builder = InlineKeyboardBuilder()

    for category in categories:
        builder.button(
            text=category['name'],
            callback_data=f"category_{category['id']}"
        )

    builder.adjust(2)  # 2 buttons per row
    return builder.as_markup()

# Tests selection
def get_tests_keyboard(tests: List[Dict[str, Any]]) -> InlineKeyboardMarkup:
    """Inline keyboard for test selection"""
    builder = InlineKeyboardBuilder()

    for test in tests:
        builder.button(
            text=test['title'],
            callback_data=f"test_{test['id']}"
        )

    builder.button(text="⬅️ Назад к категориям", callback_data="back_to_categories")
    builder.adjust(1)  # 1 button per row for tests
    return builder.as_markup()

# Test navigation
def get_test_navigation_keyboard(current_question: int, total_questions: int) -> InlineKeyboardMarkup:
    """Navigation keyboard during test taking"""
    builder = InlineKeyboardBuilder()

    # Progress indicator
    progress_text = f"Вопрос {current_question}/{total_questions}"
    builder.button(text=progress_text, callback_data="progress")

    return builder.as_markup()

# Answer options
def get_answer_options_keyboard(answers: List[Dict[str, Any]]) -> InlineKeyboardMarkup:
    """Inline keyboard with answer options"""
    builder = InlineKeyboardBuilder()

    for answer in answers:
        builder.button(
            text=answer['text'],
            callback_data=f"answer_{answer['id']}"
        )

    builder.adjust(1)  # 1 button per row for answers
    return builder.as_markup()

# Test result actions
def get_result_actions_keyboard() -> InlineKeyboardMarkup:
    """Actions after test completion"""
    builder = InlineKeyboardBuilder()

    builder.button(text="🔄 Пройти заново", callback_data="retake_test")
    builder.button(text="📋 Выбрать другой тест", callback_data="choose_another_test")
    builder.button(text="🏠 Главное меню", callback_data="main_menu")

    builder.adjust(1)
    return builder.as_markup()

# Support keyboard
def get_support_keyboard() -> InlineKeyboardMarkup:
    """Support contact options"""
    builder = InlineKeyboardBuilder()

    builder.button(text="📞 Позвонить", callback_data="call_support")
    builder.button(text="💬 Написать", url="https://t.me/support_username")  # Replace with actual username
    builder.button(text="⬅️ Назад", callback_data="back_to_menu")

    builder.adjust(1)
    return builder.as_markup()
