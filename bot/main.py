import asyncio
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.redis import RedisStorage
from redis.asyncio import Redis
import logging

from config import config
from utils.logger import bot_logger
from middlewares.auth import AuthMiddleware
from middlewares.admin import AdminMiddleware

# Import handlers
from handlers.user import start, register, menu, tests, result
from handlers.admin import admin_panel, categories, tests as admin_tests, mailing, users, stats

async def main():
    """Main bot function"""
    # Setup logging
    logging.basicConfig(level=logging.INFO)

    # Initialize bot and dispatcher
    bot = Bot(token=config.BOT_TOKEN)

    # Setup Redis storage for FSM
    redis = Redis.from_url(config.REDIS_URL)
    storage = RedisStorage(redis)

    dp = Dispatcher(storage=storage)

    # Register middlewares
    dp.message.middleware(AuthMiddleware())
    dp.callback_query.middleware(AuthMiddleware())

    # Register admin middleware for admin handlers
    admin_middleware = AdminMiddleware()

    # Include routers
    # User handlers
    dp.include_router(start.router)
    dp.include_router(register.router)
    dp.include_router(menu.router)
    dp.include_router(tests.router)
    dp.include_router(result.router)

    # Admin handlers (with admin middleware)
    dp.include_router(admin_panel.router)
    dp.include_router(categories.router)
    dp.include_router(admin_tests.router)
    dp.include_router(mailing.router)
    dp.include_router(users.router)
    dp.include_router(stats.router)

    # Apply admin middleware to admin callback queries
    @dp.callback_query.middleware
    async def admin_callback_middleware(handler, event, data):
        # Check if this is an admin callback
        admin_callbacks = [
            'admin_', 'add_', 'edit_', 'delete_', 'list_',
            'mailing_', 'stats_', 'block_', 'unblock_'
        ]

        if any(event.data.startswith(prefix) for prefix in admin_callbacks):
            return await admin_middleware(handler, event, data)

        return await handler(event, data)

    # Apply admin middleware to admin messages
    @dp.message.middleware
    async def admin_message_middleware(handler, event, data):
        # Check if this is an admin command or in admin state
        admin_commands = ['/admin', '/stats', '/mailing', '/users', '/categories', '/tests']
        admin_texts = ['админ', 'статистика', 'рассылка', 'пользователи', 'категории', 'тесты']

        is_admin_command = (
            event.text and (
                event.text in admin_commands or
                any(text in event.text.lower() for text in admin_texts)
            )
        )

        if is_admin_command:
            return await admin_middleware(handler, event, data)

        return await handler(event, data)

    # Start polling
    bot_logger.info("Bot started")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
