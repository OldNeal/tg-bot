from aiogram import F, Router
from aiogram.enums import ChatType
from aiogram.filters import Command, CommandStart
from aiogram.types import CallbackQuery, Message
from telegram_click_aio.decorator import command

from app.service.minigame import MiniGameService
from app.service.utils import DEFAULT_BOT_ERROR_HANDLER
from app.tg.callback.minigame import (
    ChessActionCall, ChessColorCall, ChessInactiveCall, ChessInviteCall, ChessJoinCall, ChessOpenDeclineCall, ChessResignCall,
    ChessSharedActionCall, ChessSharedSquareCall, ChessSquareCall, MiniGamePlayCall,
)
from app.tg.deep.base import ChessPgnDeep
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
@command(name='chess', description='Сыграть в шахматы или вызвать соперника', arguments=[], error_handler=DEFAULT_BOT_ERROR_HANDLER)
async def chess_command(message: Message, service: MiniGameService):
    reply = message.reply_to_message
    if message.chat.type in (ChatType.GROUP, ChatType.SUPERGROUP):
        opponent = reply.from_user if reply and not reply.sender_chat else None
        await service.challenge_chess(opponent)
    else:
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


@minigame_router.callback_query(ChessSharedSquareCall.filter())
async def chess_shared_square(callback: CallbackQuery, callback_data: ChessSharedSquareCall, service: MiniGameService):
    await service.shared_chess_select(callback_data.game_id, callback_data.square)
    await callback.answer()


@minigame_router.callback_query(ChessSharedActionCall.filter())
async def chess_shared_action(callback: CallbackQuery, callback_data: ChessSharedActionCall, service: MiniGameService):
    await service.shared_chess_action(callback_data.game_id, callback_data.action)
    await callback.answer()


@minigame_router.message(CommandStart(deep_link=True), F.chat.type == ChatType.PRIVATE, ChessPgnDeep.filter())
async def chess_export_start(service: MiniGameService, game_id: int):
    await service.export_chess(game_id)


@minigame_router.callback_query(ChessInviteCall.filter())
async def chess_invite(callback: CallbackQuery, service: MiniGameService):
    await service.invite_in_group()
    await callback.answer()


@minigame_router.callback_query(ChessJoinCall.filter())
async def chess_join(callback: CallbackQuery, callback_data: ChessJoinCall, service: MiniGameService):
    await service.join_chess(callback_data.game_id, callback_data.token)
    await callback.answer()


@minigame_router.callback_query(ChessOpenDeclineCall.filter())
async def chess_open_decline(callback: CallbackQuery):
    await callback.answer('Вы отклонили вызов. Другие игроки всё ещё могут его принять.', show_alert=True)


@minigame_router.callback_query(ChessColorCall.filter())
async def chess_color(callback: CallbackQuery, callback_data: ChessColorCall, service: MiniGameService):
    await service.choose_chess_color(callback_data.game_id, callback_data.color)
    await callback.answer()


@minigame_router.callback_query(ChessResignCall.filter())
async def chess_resign(callback: CallbackQuery, callback_data: ChessResignCall, service: MiniGameService):
    await service.confirm_chess_resign(callback_data.game_id, callback_data.board_id, callback_data.confirmed)
    await callback.answer()
