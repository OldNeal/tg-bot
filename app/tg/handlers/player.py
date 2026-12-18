from aiogram import Router
from aiogram.filters import Command
from aiogram.types import CallbackQuery, Message
from telegram_click_aio.decorator import command

from app.service.player import PlayerService
from app.service.utils import DEFAULT_BOT_ERROR_HANDLER
from app.tg.callback.player import PlayerCardCall
from app.tg.middlewares import ServiceMiddleware

player_router = Router(name='player')
player_router.message.middleware(ServiceMiddleware(PlayerService))
player_router.callback_query.middleware(ServiceMiddleware(PlayerService))


@player_router.message(Command('player'))
@command(name='player', description='Карточка игрока', arguments=[], error_handler=DEFAULT_BOT_ERROR_HANDLER)
async def player_command(message: Message, service: PlayerService):
    await service.card()


@player_router.callback_query(PlayerCardCall.filter())
async def player_card(callback: CallbackQuery, service: PlayerService):
    await service.card()
    await callback.answer()
