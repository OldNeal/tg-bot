from aiogram import Router
from aiogram.filters import Command
from aiogram.types import CallbackQuery, Message
from telegram_click_aio.decorator import command

from app.service.minigame import MiniGameService
from app.service.utils import DEFAULT_BOT_ERROR_HANDLER
from app.tg.callback.minigame import MiniGamePlayCall, ChessSquareCall, ChessInactiveCall, ChessActionCall
from app.tg.middlewares import ServiceMiddleware

minigame_router = Router(name='minigame')
minigame_router.message.middleware(ServiceMiddleware(MiniGameService))
minigame_router.callback_query.middleware(ServiceMiddleware(MiniGameService))


@minigame_router.message(Command('minigame'))
@command(
    name='minigame',
    description='Сыграть в камень, ножницы, бумагу',
    arguments=[],
    error_handler=DEFAULT_BOT_ERROR_HANDLER,
)
async def minigame_command(message: Message, service: MiniGameService):
    await service.start()


@minigame_router.callback_query(MiniGamePlayCall.filter())
async def minigame_play(callback: CallbackQuery, callback_data: MiniGamePlayCall, service: MiniGameService):
    await service.play(callback_data.choice)
    await callback.answer()


@minigame_router.message(Command('chess'))
@command(name='chess', description='Открыть шахматную доску', arguments=[], error_handler=DEFAULT_BOT_ERROR_HANDLER)
async def chess_command(message: Message, service: MiniGameService):
    await service.start_chess()


@minigame_router.callback_query(ChessSquareCall.filter())
async def chess_square(callback: CallbackQuery, callback_data: ChessSquareCall, service: MiniGameService):
    await service.select_chess(callback_data.square)
    await callback.answer()


@minigame_router.callback_query(ChessInactiveCall.filter())
async def chess_inactive(callback: CallbackQuery):
    await callback.answer()


@minigame_router.callback_query(ChessActionCall.filter())
async def chess_action(callback: CallbackQuery, callback_data: ChessActionCall, service: MiniGameService):
    await service.chess_action(callback_data.action)
    await callback.answer()
