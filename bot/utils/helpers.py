from datetime import datetime, timedelta
from typing import Optional

def calculate_percentage(correct_answers: int, total_questions: int) -> int:
    """Calculate percentage score"""
    if total_questions == 0:
        return 0
    return round((correct_answers / total_questions) * 100)

def format_phone_number(phone: str) -> str:
    """Format phone number for display"""
    if phone.startswith('+'):
        return phone
    return f"+{phone}"

def get_date_range(period: str) -> tuple[datetime, datetime]:
    """Get date range for statistics"""
    now = datetime.now()

    if period == "week":
        start_date = now - timedelta(days=7)
    elif period == "month":
        start_date = now - timedelta(days=30)
    elif period == "year":
        start_date = now - timedelta(days=365)
    else:
        raise ValueError(f"Invalid period: {period}")

    return start_date, now

def escape_markdown(text: str) -> str:
    """Escape markdown special characters"""
    escape_chars = ['_', '*', '[', ']', '(', ')', '~', '`', '>', '#', '+', '-', '=', '|', '{', '}', '.', '!']
    for char in escape_chars:
        text = text.replace(char, f'\\{char}')
    return text

def truncate_text(text: str, max_length: int = 50) -> str:
    """Truncate text to specified length"""
    if len(text) <= max_length:
        return text
    return text[:max_length - 3] + "..."

def validate_answer_count(answers: list) -> bool:
    """Validate that answer count is within limits"""
    from config import config
    return config.MIN_ANSWERS_PER_QUESTION <= len(answers) <= config.MAX_ANSWERS_PER_QUESTION

def validate_question_count(questions: list) -> bool:
    """Validate that question count is within limits"""
    from config import config
    return 1 <= len(questions) <= config.MAX_QUESTIONS_PER_TEST
