from aiogram import Router, F
from aiogram.types import Message, Contact
from aiogram.fsm.context import FSMContext

from states import RegistrationStates
from keyboards.user import get_main_menu_keyboard, get_registration_keyboard
from services.user_service import UserService
from database.session import get_db
from utils.logger import bot_logger

router = Router()

@router.message(F.contact)
async def handle_contact(message: Message, state: FSMContext):
    """Handle contact sharing for registration"""
    if not message.contact:
        return

    user_id = message.from_user.id
    phone = message.contact.phone_number

    # Check if this is the user's own contact
    if message.contact.user_id != user_id:
        await message.answer(
            "❌ Пожалуйста, поделитесь своим собственным номером телефона.",
            reply_markup=get_registration_keyboard()
        )
        return

    async for session in get_db():
        # Check if user already exists
        existing_user = await UserService.get_user_by_telegram_id(session, user_id)
        if existing_user:
            await message.answer(
                "✅ Вы уже зарегистрированы!\n\nВыберите действие:",
                reply_markup=get_main_menu_keyboard()
            )
            return

        # Start registration process
        await state.set_state(RegistrationStates.waiting_for_name)
        await state.update_data(phone=phone)

        await message.answer(
            "📝 Отлично! Теперь введите ваше ФИО (Фамилия Имя Отчество):"
        )

        bot_logger.info(f"User {user_id} started registration with phone {phone}")

@router.message(RegistrationStates.waiting_for_name)
async def handle_full_name(message: Message, state: FSMContext):
    """Handle full name input during registration"""
    full_name = message.text.strip()

    if len(full_name.split()) < 2:
        await message.answer(
            "❌ Пожалуйста, введите полное ФИО (минимум фамилия и имя)."
        )
        return

    user_id = message.from_user.id
    data = await state.get_data()
    phone = data.get('phone')

    async for session in get_db():
        # Create new user
        user = await UserService.create_user(
            session=session,
            telegram_id=user_id,
            full_name=full_name,
            phone=phone
        )

        await state.clear()

        await message.answer(
            f"✅ Регистрация завершена!\n\n"
            f"👤 ФИО: {user.full_name}\n"
            f"📞 Телефон: {user.phone}\n\n"
            "Теперь вы можете пользоваться ботом.",
            reply_markup=get_main_menu_keyboard()
        )

        bot_logger.info(f"User {user_id} completed registration: {full_name}")

@router.message(F.text == "Зарегистрироваться")
async def cmd_register(message: Message, state: FSMContext):
    """Handle manual registration command"""
    user_id = message.from_user.id

    async for session in get_db():
        user = await UserService.get_user_by_telegram_id(session, user_id)
        if user:
            await message.answer(
                "✅ Вы уже зарегистрированы!",
                reply_markup=get_main_menu_keyboard()
            )
            return

    await message.answer(
        "📱 Для регистрации поделитесь своим контактом:",
        reply_markup=get_registration_keyboard()
    )
