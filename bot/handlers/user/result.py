from aiogram import Router, F
from aiogram.types import CallbackQuery
from aiogram.fsm.context import FSMContext

from states import TestTakingStates
from keyboards.user import get_main_menu_keyboard
from utils.logger import bot_logger

router = Router()

@router.callback_query(F.data == "show_detailed_results", TestTakingStates.showing_result)
async def show_detailed_results(callback: CallbackQuery, state: FSMContext):
    """Show detailed test results with all questions and answers"""
    data = await state.get_data()
    test_session = data.get("test_session", {})

    if not test_session.get("answers"):
        await callback.answer("❌ Результаты не найдены")
        return

    # Build detailed results text
    results_text = f"📋 Детальные результаты\n\n{test_session['test_title']}\n\n"

    for i, answer in enumerate(test_session["answers"], 1):
        status = "✅" if answer["is_correct"] else "❌"
        results_text += f"{i}. {answer['question_text'][:50]}...\n"
        results_text += f"{status} Ваш ответ: {answer['selected_answer']}\n\n"

    # Split long messages if needed
    if len(results_text) > 4000:
        # Send in parts
        parts = [results_text[i:i+4000] for i in range(0, len(results_text), 4000)]
        for part in parts[:-1]:
            await callback.message.answer(part)

        await callback.message.answer(
            parts[-1],
            reply_markup=get_main_menu_keyboard()
        )
    else:
        await callback.message.edit_text(
            text=results_text.strip(),
            reply_markup=get_main_menu_keyboard()
        )

    await state.clear()
    bot_logger.info(f"User {callback.from_user.id} viewed detailed results for test {test_session.get('test_id')}")

@router.callback_query(TestTakingStates.showing_result)
async def handle_result_actions(callback: CallbackQuery, state: FSMContext):
    """Handle other result actions that don't require detailed view"""
    # For actions that don't show detailed results, just acknowledge
    await callback.answer()

    # If it's not the detailed results action, the specific handlers will manage it
    # This is just a fallback to ensure callback is answered
