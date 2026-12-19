from app.command_metadata import COMMAND_METADATA
from aiogram import Router
from aiogram.filters import Command
from aiogram.types import CallbackQuery, Message
from telegram_click_aio.decorator import command

from app.service.achievement import AchievementService
from app.service.utils import DEFAULT_BOT_ERROR_HANDLER
from app.tg.callback.achievement import AchievementBackCall, AchievementCardCall, AchievementCardTokenCall, AchievementPageCall
from app.tg.middlewares import ServiceMiddleware


achievement_router = Router(name='achievement')
achievement_router.message.middleware(ServiceMiddleware(AchievementService))
achievement_router.callback_query.middleware(ServiceMiddleware(AchievementService))


@achievement_router.message(Command('achievements'))
@command(
    name='achievements',
    description=COMMAND_METADATA['achievements']['description'],
    arguments=[],
    error_handler=DEFAULT_BOT_ERROR_HANDLER,
)
async def achievement_command(message: Message, service: AchievementService):
    await service.collection()


@achievement_router.callback_query(AchievementPageCall.filter())
async def achievement_page(callback: CallbackQuery, callback_data: AchievementPageCall, service: AchievementService):
    await service.collection(
        callback_data.page, show_all=callback_data.show_all, origin=callback_data.origin,
    )
    await callback.answer()


@achievement_router.callback_query(AchievementBackCall.filter())
async def achievement_back(callback: CallbackQuery, callback_data: AchievementBackCall, service: AchievementService):
    await service.collection(
        callback_data.page, show_all=callback_data.where == 'all', origin=callback_data.origin,
    )
    await callback.answer()


@achievement_router.callback_query(AchievementCardCall.filter())
async def achievement_card(callback: CallbackQuery, callback_data: AchievementCardCall, service: AchievementService):
    await service.card(
        callback_data.code, callback_data.page,
        show_all=callback_data.show_all, origin=callback_data.origin,
    )
    await callback.answer()


@achievement_router.callback_query(AchievementCardTokenCall.filter())
async def achievement_card_token(callback: CallbackQuery, callback_data: AchievementCardTokenCall, service: AchievementService):
    await service.card_by_token(
        callback_data.code, callback_data.page,
        show_all=callback_data.show_all, origin=callback_data.origin,
    )
    await callback.answer()
