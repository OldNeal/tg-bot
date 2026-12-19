from app.command_metadata import COMMAND_METADATA
from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import CallbackQuery, Message
from aiogram.fsm.storage.memory import SimpleEventIsolation
from aiogram.fsm.storage.redis import RedisStorage
from telegram_click_aio.decorator import command

from app.exception.history_edit import HistoryInputError
from app.service.history_edit import HistoryEditService
from app.service.utils import DEFAULT_BOT_ERROR_HANDLER
from app.tg.args.history_edit import history_arguments
from app.tg.callback.beyonder import BeyonderHistoryEditCall
from app.tg.fsm.state import BeyonderState
from app.tg.middlewares import ServiceMiddleware
from config import storage


history_edit_router = Router()
history_isolation = storage.create_isolation() if isinstance(storage, RedisStorage) else SimpleEventIsolation()
history_edit_router.message.middleware(ServiceMiddleware(HistoryEditService))
history_edit_router.callback_query.middleware(ServiceMiddleware(HistoryEditService))


@history_edit_router.message(Command('history_add'))
@command(
    name='history_add',
    description=COMMAND_METADATA['history_add']['description'],
    arguments=history_arguments,
    error_handler=DEFAULT_BOT_ERROR_HANDLER,
)
async def history_add(
    message: Message, service: HistoryEditService, user: str | None = None, date: str | None = None,
    old: str | None = None, new: str | None = None, note: str | None = None,
):
    async with history_isolation.lock(service.fsm.state.key):
        await service.fsm.migrate_legacy()
        await service.history_start({'user': user, 'date': date, 'old': old, 'new': new, 'note': note})


@history_edit_router.message(BeyonderState.history_input, F.text, ~F.text.startswith('/'))
async def history_input(message: Message, service: HistoryEditService):
    async with history_isolation.lock(service.fsm.state.key):
        await service.fsm.migrate_legacy()
        if await service.fsm.get_state() == BeyonderState.history_input.state:
            await service.history_input()


@history_edit_router.callback_query(BeyonderHistoryEditCall.filter())
async def history_action(callback: CallbackQuery, callback_data: BeyonderHistoryEditCall, service: HistoryEditService):
    if callback_data.action not in ('confirm', 'cancel'):
        raise HistoryInputError(detail='Неизвестное действие.')
    async with history_isolation.lock(service.fsm.state.key):
        await service.fsm.migrate_legacy()
        await service.history_finish(callback_data.action == 'confirm')
