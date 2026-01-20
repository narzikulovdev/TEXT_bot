from aiogram.fsm.state import State, StatesGroup

class RegistrationStates(StatesGroup):
    """States for user registration"""
    waiting_for_name = State()
    waiting_for_phone = State()

class TestTakingStates(StatesGroup):
    """States for test taking process"""
    choosing_category = State()
    choosing_test = State()
    taking_test = State()
    showing_result = State()

class AdminTestCreationStates(StatesGroup):
    """States for admin test creation"""
    waiting_for_title = State()
    waiting_for_category = State()
    creating_questions = State()
    waiting_for_question_text = State()
    waiting_for_answers = State()
    waiting_for_correct_answer = State()

class AdminCategoryStates(StatesGroup):
    """States for admin category management"""
    waiting_for_category_name = State()

class AdminMailingStates(StatesGroup):
    """States for admin mailing"""
    choosing_mailing_type = State()
    waiting_for_text = State()
    waiting_for_image = State()
    waiting_for_buttons = State()

class AdminUserManagementStates(StatesGroup):
    """States for admin user management"""
    waiting_for_phone = State()
    choosing_action = State()
