import asyncio
from aiogram.exceptions import TelegramBadRequest
from aiogram_sentinel import Sentinel

from config import dp, bot, to_menu_cmds, settings, sentinel_config, scheduler
from app.tg.handlers.base import base_router
from app.tg.handlers.telegram_bridge import create_telegram_bridge
from app.tg.middlewares import (BotLogMessageMiddleware,
                                BotLogCallbackQueryMiddleware,
                                ExceptionMessageMiddleware,
                                ExceptionCallbackQueryMiddleware,
                                GroupMessageInteractionMiddleware,
                                UserUpdateMiddleware,
                                ButtonUnavailableMiddleware,
                                CommandUnavailableMiddleware)
from app.card.client import client as card_client
from app.logic.base import BaseLogic as logic
from app.logging.base import botlog
from app.redis.store import store
from app.service.message import message_sender
from app.service.group_message import group_message_cleaner

async def update_bot_info():
    try:
        bot_info = await bot.get_me()
        settings.info['main'] = bot_info
        botlog.logger.info('Телеграм доступен')
        return bot_info
    except TelegramBadRequest:
        botlog.logger.critical('Телеграм недоступен')
        await bot.session.close()
        asyncio.get_running_loop().stop()

@botlog.logger.catch(reraise=True)
async def main():
    try:
        botlog.logger.info('Бот запускается')
        bot_info = await update_bot_info()
        await logic.test_core_connect(True)
        await store.ping()
        if bot_info:
            interaction_middleware = GroupMessageInteractionMiddleware()
            dp.message.outer_middleware(interaction_middleware)
            dp.callback_query.outer_middleware(interaction_middleware)
            dp.message.middleware(BotLogMessageMiddleware())
            dp.callback_query.middleware(BotLogCallbackQueryMiddleware())
            dp.message.middleware(UserUpdateMiddleware())
            dp.callback_query.middleware(UserUpdateMiddleware())
            dp.message.middleware(ExceptionMessageMiddleware())
            dp.callback_query.middleware(ExceptionCallbackQueryMiddleware())
            dp.message.middleware(ButtonUnavailableMiddleware())
            dp.callback_query.middleware(CommandUnavailableMiddleware())
            if settings.telegram_bridge_source_id:
                dp.include_router(create_telegram_bridge(
                    settings.telegram_bridge_source_id, settings.telegram_bridge_file_limit,
                ))
            await Sentinel().setup(dp, sentinel_config, base_router)
            botlog.start()
            message_sender.start()
            group_message_cleaner.start()
            if not scheduler.running:
                scheduler.start()
            await bot.delete_webhook(drop_pending_updates=not settings.telegram_bridge_source_id)
            await to_menu_cmds()
            await dp.start_polling(bot)
    except Exception as e:
        botlog.logger.critical(e)
    finally:
        botlog.stop()


@dp.shutdown()
async def stop(bot):
    if scheduler.running:
        scheduler.shutdown(wait=False)
    await dp.storage.close()
    await card_client.aclose()
    await store.close()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except RuntimeError as e:
        botlog.stop()
