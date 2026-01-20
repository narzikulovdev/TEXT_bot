from aiogram import Router, F
from aiogram.types import CallbackQuery, Message
from aiogram.fsm.context import FSMContext

from states import TestTakingStates
from keyboards.user import get_tests_keyboard, get_answer_options_keyboard, get_result_actions_keyboard
from services.test_service import TestService
from utils.helpers import calculate_percentage
from utils.logger import bot_logger

router = Router()

@router.callback_query(F.data.startswith("category_"))
async def choose_category(callback: CallbackQuery, state: FSMContext):
    """Handle category selection"""
    category_id = int(callback.data.split("_")[1])

    async for session in get_db():
        category = await TestService.get_category_by_id(session, category_id)
        if not category:
            await callback.answer("❌ Категория не найдена")
            return

        tests = await TestService.get_tests_by_category(session, category_id)
        if not tests:
            await callback.message.edit_text(
                f"❌ В категории '{category.name}' пока нет тестов.\n"
                "Выберите другую категорию или обратитесь к администратору."
            )
            return

        tests_dict = [{"id": test.id, "title": test.title} for test in tests]

        await state.set_state(TestTakingStates.choosing_test)
        await state.update_data(category_id=category_id, category_name=category.name)

        await callback.message.edit_text(
            f"📝 Тесты в категории '{category.name}':",
            reply_markup=get_tests_keyboard(tests_dict)
        )

        bot_logger.info(f"User {callback.from_user.id} selected category {category_id}")

@router.callback_query(F.data.startswith("test_"))
async def start_test(callback: CallbackQuery, state: FSMContext):
    """Handle test selection and start"""
    test_id = int(callback.data.split("_")[1])

    async for session in get_db():
        test = await TestService.get_test_by_id(session, test_id)
        if not test:
            await callback.answer("❌ Тест не найден")
            return

        if not test.questions:
            await callback.answer("❌ В этом тесте нет вопросов")
            return

        # Prepare test data
        questions = []
        for q in test.questions:
            question_data = {
                "id": q.id,
                "text": q.text,
                "image": q.image,
                "answers": [{"id": a.id, "text": a.text} for a in q.answers]
            }
            questions.append(question_data)

        # Initialize test session
        test_session = {
            "test_id": test_id,
            "test_title": test.title,
            "category_name": test.category.name,
            "questions": questions,
            "current_question": 0,
            "answers": [],  # Will store user's answers
            "correct_answers": 0,
            "total_questions": len(questions)
        }

        await state.set_state(TestTakingStates.taking_test)
        await state.update_data(test_session=test_session)

        # Show first question
        await show_question(callback.message, test_session, 0, callback.bot)

        bot_logger.info(f"User {callback.from_user.id} started test {test_id}")

async def show_question(message, test_session, question_index, bot=None):
    """Show question to user"""
    question = test_session["questions"][question_index]

    text = f"❓ Вопрос {question_index + 1}/{test_session['total_questions']}\n\n{question['text']}"

    # Send or edit message
    if bot and hasattr(message, 'edit_text'):
        # This is a callback, edit the message
        if question.get('image'):
            # For questions with images, we need to send a new message
            await message.answer_photo(
                photo=question['image'],
                caption=text,
                reply_markup=get_answer_options_keyboard(question['answers'])
            )
        else:
            await message.edit_text(
                text=text,
                reply_markup=get_answer_options_keyboard(question['answers'])
            )
    else:
        # This is the first message
        if question.get('image'):
            await message.answer_photo(
                photo=question['image'],
                caption=text,
                reply_markup=get_answer_options_keyboard(question['answers'])
            )
        else:
            await message.answer(
                text=text,
                reply_markup=get_answer_options_keyboard(question['answers'])
            )

@router.callback_query(F.data.startswith("answer_"), TestTakingStates.taking_test)
async def handle_answer(callback: CallbackQuery, state: FSMContext):
    """Handle user's answer selection"""
    answer_id = int(callback.data.split("_")[1])

    data = await state.get_data()
    test_session = data.get("test_session", {})
    current_question = test_session.get("current_question", 0)

    # Find the selected answer and check if it's correct
    question = test_session["questions"][current_question]
    selected_answer = None
    is_correct = False

    async for session in get_db():
        from models.answer import Answer
        db_answer = await session.get(Answer, answer_id)
        if db_answer:
            selected_answer = {"id": db_answer.id, "text": db_answer.text}
            is_correct = db_answer.is_correct

    if not selected_answer:
        await callback.answer("❌ Ответ не найден")
        return

    # Store the answer
    user_answer = {
        "question_id": question["id"],
        "question_text": question["text"],
        "selected_answer": selected_answer["text"],
        "selected_answer_id": answer_id,
        "is_correct": is_correct
    }

    test_session["answers"].append(user_answer)
    if is_correct:
        test_session["correct_answers"] = test_session.get("correct_answers", 0) + 1

    # Move to next question or finish test
    next_question = current_question + 1
    if next_question >= test_session["total_questions"]:
        # Test completed
        await finish_test(callback, state)
    else:
        # Show next question
        test_session["current_question"] = next_question
        await state.update_data(test_session=test_session)
        await show_question(callback.message, test_session, next_question)

    await callback.answer()

async def finish_test(callback: CallbackQuery, state: FSMContext):
    """Finish test and calculate results"""
    data = await state.get_data()
    test_session = data.get("test_session", {})
    user = data.get("user")

    # Get results from test session
    correct_answers = test_session.get("correct_answers", 0)
    total_questions = test_session["total_questions"]
    percentage = calculate_percentage(correct_answers, total_questions)

    async for session in get_db():
        # Save result
        await TestService.save_test_result(
            session=session,
            user_id=user.id,
            test_id=test_session["test_id"],
            score=percentage
        )

        # Send notification to admins
        from services.mailing_service import MailingService
        from config import config

        await MailingService.send_test_completion_notification(
            bot=callback.bot,
            admin_ids=config.ADMIN_IDS,
            user_info={
                "full_name": user.full_name,
                "phone": user.phone,
                "telegram_id": user.telegram_id
            },
            test_info={
                "title": test_session["test_title"],
                "category_name": test_session["category_name"]
            },
            score=percentage
        )

    # Show results
    result_text = f"""
🏁 Тест завершен!

📊 Результат: {percentage}%
✅ Правильных ответов: {correct_answers}/{total_questions}

{test_session["test_title"]}
Категория: {test_session["category_name"]}
"""

    await state.set_state(TestTakingStates.showing_result)
    await callback.message.edit_text(
        text=result_text.strip(),
        reply_markup=get_result_actions_keyboard()
    )

    bot_logger.info(f"User {callback.from_user.id} completed test {test_session['test_id']} with {percentage}%")

@router.callback_query(F.data == "retake_test", TestTakingStates.showing_result)
async def retake_test(callback: CallbackQuery, state: FSMContext):
    """Handle retake test"""
    data = await state.get_data()
    test_session = data.get("test_session", {})

    # Reset test session
    test_session["current_question"] = 0
    test_session["answers"] = []
    test_session["correct_answers"] = 0

    await state.set_state(TestTakingStates.taking_test)
    await state.update_data(test_session=test_session)

    # Show first question again
    await show_question(callback.message, test_session, 0)

@router.callback_query(F.data == "choose_another_test", TestTakingStates.showing_result)
async def choose_another_test(callback: CallbackQuery, state: FSMContext):
    """Handle choose another test"""
    # Go back to category selection
    async for session in get_db():
        categories = await TestService.get_categories(session)
        categories_dict = [{"id": cat.id, "name": cat.name} for cat in categories]

        await state.set_state(TestTakingStates.choosing_category)
        await callback.message.edit_text(
            "📂 Выберите категорию теста:",
            reply_markup=get_categories_keyboard(categories_dict)
        )
