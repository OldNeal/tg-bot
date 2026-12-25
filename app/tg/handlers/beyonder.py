from app.command_metadata import COMMAND_METADATA
from datetime import datetime, timedelta

from telegram_click_aio.decorator import command
from aiogram.types import Message, CallbackQuery
from aiogram import Router, F, flags
from aiogram.filters import Command
from aiogram.fsm.storage.memory import SimpleEventIsolation
from aiogram.fsm.storage.redis import RedisStorage
from config import storage

from app.service.beyonder import BeyonderService
from app.service.utils import DEFAULT_BOT_ERROR_HANDLER
from app.tg.args import Requireds, Optionals
from app.tg.callback.beyonder import (
    BeyonderBackCall,
    BeyonderHistoryCall,
    BeyonderHistoryRestoreCall,
    BeyonderInfoCall,
    BeyonderInfoByIdCall,
    BeyonderListCall,
    BeyonderListPageCall,
    BeyonderContextPageCall,
    BeyonderMethodActionBackCall,
    BeyonderMeditationCall,
    BeyonderStudyMethodActionCall,
    BeyonderTimeInfoCall,
    BeyonderUpSeqCall,
    BeyonderOtherPathCall,
    PromotionPathsCall,
    PromotionBackCall,
    DrinkCall,
    KillCall,
)
from app.tg.callback.back_values import BeyonderBackValues
from app.tg.fsm.state import BeyonderState
from app.tg.middlewares import ServiceMiddleware

beyonder_router = Router()
meditation_isolation = storage.create_isolation() if isinstance(storage, RedisStorage) else SimpleEventIsolation()
beyonder_router.message.middleware(ServiceMiddleware(BeyonderService))
beyonder_router.callback_query.middleware(ServiceMiddleware(BeyonderService))


@beyonder_router.message(Command('beyonder'))
@command(
    name='beyonder',
    arguments=[
        Optionals.tg_id,
        Optionals.to_json,
        Optionals.is_reply,
        Optionals.is_admin
    ],
    description=COMMAND_METADATA['beyonder']['description'],
    error_handler=DEFAULT_BOT_ERROR_HANDLER
)
async def cmd(
    message: Message,
    service: BeyonderService,
    purpose_tg_id: int | None = None,
    to_json: bool = False,
    is_reply: bool = False,
    is_admin: bool = False
):
    await service.info(purpose_tg_id, origin='direct')


@beyonder_router.callback_query(BeyonderInfoByIdCall.filter())
async def info_by_id(callback: CallbackQuery, callback_data: BeyonderInfoByIdCall, service: BeyonderService):
    await service.info(user_id=callback_data.user_id, origin=callback_data.origin)


@beyonder_router.callback_query(BeyonderInfoCall.filter())
async def call(
    callback: CallbackQuery,
    callback_data: BeyonderInfoCall,
    service: BeyonderService
):
    await service.info(callback_data.purpose_tg_id)

@beyonder_router.callback_query(BeyonderHistoryCall.filter())
async def advancement_history_call(
    callback: CallbackQuery,
    callback_data: BeyonderHistoryCall,
    service: BeyonderService,
):
    await service.advancement_history(callback_data.user_id, callback_data.page)


@beyonder_router.callback_query(BeyonderHistoryRestoreCall.filter())
async def restore_advancement_history_call(callback: CallbackQuery, service: BeyonderService):
    await service.restore_advancement_history()


@beyonder_router.callback_query(BeyonderStudyMethodActionCall.filter())
async def study_method_action_call(
    callback: CallbackQuery,
    callback_data: BeyonderStudyMethodActionCall,
    service: BeyonderService,
):
    await service.start_method_action_study()

@beyonder_router.callback_query(BeyonderMethodActionBackCall.filter())
async def method_action_back_call(
    callback: CallbackQuery,
    callback_data: BeyonderMethodActionBackCall,
    service: BeyonderService,
):
    await service.cancel_method_action_study(callback_data.purpose_tg_id)

@beyonder_router.message(BeyonderState.method_action_study, F.text, ~F.text.startswith('/'))
async def study_method_action_input(message: Message, service: BeyonderService):
    prompt_message = await service.fsm.get_message()
    await service.study_method_action_input()
    await service.fsm.set_state()
    await service.bot.delete_message(*prompt_message)
    await service.fsm.remove_message()


@beyonder_router.callback_query(BeyonderMeditationCall.filter())
async def meditation_call(callback: CallbackQuery, callback_data: BeyonderMeditationCall, service: BeyonderService):
    async with meditation_isolation.lock(service.fsm.state.key):
        await service.meditation_action(callback_data.action, callback_data.token)


@beyonder_router.message(BeyonderState.meditation_input, F.text, ~F.text.startswith('/'))
async def meditation_input(message: Message, service: BeyonderService):
    async with meditation_isolation.lock(service.fsm.state.key):
        if await service.fsm.get_state() != BeyonderState.meditation_input.state or not await service.fsm.is_prompt_reply(message):
            return
        try:
            points = int(message.text.strip())
        except ValueError:
            points = 0
        await service.meditation_input(points)


@beyonder_router.message(Command('drink'))
@command(
    name='drink',
    description=COMMAND_METADATA['drink']['description'],
    arguments=[
        Optionals.path_name,
        Optionals.drink_seq,
        Optionals.tg_id,
        Optionals.to_json,
        Optionals.is_reply,
        Optionals.is_admin
    ],
    error_handler=DEFAULT_BOT_ERROR_HANDLER
)
async def cmd(
    message: Message,
    service: BeyonderService,
    path_name: str | None = None,
    seq: int = 9,
    purpose_tg_id: int | None = None,
    to_json: bool = False,
    is_reply: bool = False,
    is_admin: bool = False
):
    await service.drink(path_name=path_name, seq=seq, purpose_tg_id=purpose_tg_id)


@beyonder_router.callback_query(DrinkCall.filter())
async def call(
    callback: CallbackQuery,
    callback_data: DrinkCall,
    service: BeyonderService
):
    await service.drink(path_id=callback_data.path_id, purpose_tg_id=callback_data.purpose_tg_id, seq=callback_data.seq or 9)


@beyonder_router.callback_query(BeyonderTimeInfoCall.filter())
async def call(
    callback: CallbackQuery,
    callback_data: BeyonderTimeInfoCall,
    service: BeyonderService
):
    await service.time_info(purpose_tg_id=callback_data.purpose_tg_id)


@beyonder_router.callback_query(BeyonderUpSeqCall.filter())
async def call(
    callback: CallbackQuery,
    callback_data: BeyonderUpSeqCall,
    service: BeyonderService
):
    if callback_data.confirmed is True:
        await service.confirm_upseq(
            seq=callback_data.seq,
            path_id=callback_data.path_id,
            purpose_tg_id=callback_data.purpose_tg_id,
        )
    elif callback_data.confirmed is False:
        await service.cancel_upseq()
    else:
        await service.upseq(
            seq=callback_data.seq,
            path_name=callback_data.path_name,
            path_id=callback_data.path_id,
            purpose_tg_id=callback_data.purpose_tg_id,
        )


@beyonder_router.message(Command('upseq'))
@command(
    name='upseq',
    description=COMMAND_METADATA['upseq']['description'],
    arguments=[
        Optionals.seq,
        Optionals.path_name,
        Optionals.tg_id,
        Optionals.to_json,
        Optionals.is_reply,
        Optionals.is_admin
    ],
    error_handler=DEFAULT_BOT_ERROR_HANDLER
)
async def cmd(
    message: Message,
    service: BeyonderService,
    seq: int | None = None,
    path_name: str | None = None,
    purpose_tg_id: int | None = None,
    to_json: bool = False,
    is_reply: bool = False,
    is_admin: bool = False
):
    await service.upseq(seq=seq, path_name=path_name, purpose_tg_id=purpose_tg_id)


@beyonder_router.message(Command('downseq'))
@command(
    name='downseq',
    description=COMMAND_METADATA['downseq']['description'],
    arguments=[
        Optionals.seq,
        Optionals.path_name,
        Optionals.tg_id,
        Optionals.to_json,
        Optionals.is_reply,
        Optionals.is_admin
    ],
    error_handler=DEFAULT_BOT_ERROR_HANDLER
)
async def cmd(
    message: Message,
    service: BeyonderService,
    seq: int | None = None,
    path_name: str | None = None,
    purpose_tg_id: int | None = None,
    to_json: bool = False,
    is_reply: bool = False,
    is_admin: bool = False
):
    await service.dowseq(seq=seq, path_name=path_name, purpose_tg_id=purpose_tg_id)


@beyonder_router.message(Command('kill'))
@command(
    name='kill',
    description=COMMAND_METADATA['kill']['description'],
    arguments=[
        Optionals.tg_id,
        Optionals.to_json,
        Optionals.is_reply,
        Optionals.is_admin
    ],
    error_handler=DEFAULT_BOT_ERROR_HANDLER
)
async def cmd(
    message: Message,
    service: BeyonderService,
    purpose_tg_id: int | None = None,
    to_json: bool = False,
    is_reply: bool = False,
    is_admin: bool = False
):
    await service.kill(purpose_tg_id=purpose_tg_id, is_admin=is_admin)


@beyonder_router.callback_query(KillCall.filter(F.accert == True))
async def call(
    callback: CallbackQuery,
    callback_data: KillCall,
    service: BeyonderService
):
    await service.accert_kill(callback_data.purpose_tg_id)

@beyonder_router.callback_query(KillCall.filter(F.cancel == True))
async def call(
    callback: CallbackQuery,
    callback_data: KillCall,
    service: BeyonderService
):
    await service.cancel_kill(callback_data.purpose_tg_id)

@beyonder_router.callback_query(KillCall.filter())
async def call(
    callback: CallbackQuery,
    callback_data: KillCall,
    service: BeyonderService
):
    await service.kill(callback_data.purpose_tg_id)


@beyonder_router.message(Command('time'), F.text.contains('redact'))
@command(
    name='time redact',
    description=COMMAND_METADATA['time redact']['description'],
    arguments=[
        Requireds.time_mode,
        Requireds.duration,
        Optionals.tg_id,
        Optionals.to_json,
        Optionals.is_reply,
        Optionals.is_admin
    ],
    error_handler=DEFAULT_BOT_ERROR_HANDLER
)
async def cmd(
    message: Message,
    service: BeyonderService,
    time_mode: str,
    duration: timedelta,
    purpose_tg_id: int | None = None,
    to_json: bool = False,
    is_reply: bool = False,
    is_admin: bool = False
):
    await service.time_redact(duration=duration, purpose_tg_id=purpose_tg_id)


@beyonder_router.message(Command('time'), F.text.contains('replace'))
@command(
    name='time replace',
    description=COMMAND_METADATA['time replace']['description'],
    arguments=[
        Requireds.time_mode,
        Requireds.date,
        Optionals.tg_id,
        Optionals.to_json,
        Optionals.is_reply,
        Optionals.is_admin
    ],
    error_handler=DEFAULT_BOT_ERROR_HANDLER
)
async def cmd(
    message: Message,
    service: BeyonderService,
    time_mode: str,
    datetime_arg: datetime,
    purpose_tg_id: int | None = None,
    to_json: bool = False,
    is_reply: bool = False,
    is_admin: bool = False
):
    await service.time_replace(datetime_arg=datetime_arg, purpose_tg_id=purpose_tg_id)


@beyonder_router.message(Command('time'), F.text.contains('info'))
@command(
    name='time info',
    description=COMMAND_METADATA['time info']['description'],
    arguments=[
        Optionals.time_mode,
        Optionals.tg_id,
        Optionals.to_json,
        Optionals.is_reply,
        Optionals.is_admin
    ],
    error_handler=DEFAULT_BOT_ERROR_HANDLER
)
async def cmd(
    message: Message,
    service: BeyonderService,
    time_mode: str = 'info',
    purpose_tg_id: int | None = None,
    to_json: bool = False,
    is_reply: bool = False,
    is_admin: bool = False
):
    await service.time_info(purpose_tg_id=purpose_tg_id)


@beyonder_router.message(Command('time'))
@command(
    name='time',
    description=COMMAND_METADATA['time']['description'],
    arguments=[
        Optionals.tg_id,
        Optionals.to_json,
        Optionals.is_reply,
        Optionals.is_admin
    ],
    error_handler=DEFAULT_BOT_ERROR_HANDLER
)
async def cmd(
    message: Message,
    service: BeyonderService,
    purpose_tg_id: int | None = None,
    to_json: bool = False,
    is_reply: bool = False,
    is_admin: bool = False
):
    await service.time_info(purpose_tg_id=purpose_tg_id)


@beyonder_router.callback_query(BeyonderListCall.filter())
async def call(
    callback: CallbackQuery,
    callback_data: BeyonderListCall,
    service: BeyonderService
):
    await service.list(callback_data.path_id)


@beyonder_router.callback_query(BeyonderListPageCall.filter())
async def call(
    callback: CallbackQuery,
    callback_data: BeyonderListPageCall,
    service: BeyonderService
):
    await service.list(callback_data.path_id, callback_data.page, where=callback_data.where)


@beyonder_router.callback_query(BeyonderBackCall.filter(F.where == BeyonderBackValues.list))
async def call(
    callback: CallbackQuery,
    callback_data: BeyonderBackCall,
    service: BeyonderService
):
    await service.list()

@beyonder_router.callback_query(BeyonderContextPageCall.filter())
async def beyonder_context_page(callback: CallbackQuery, callback_data: BeyonderContextPageCall, service: BeyonderService):
    await service.list(page=callback_data.page, context_ref=callback_data.context_ref)

@beyonder_router.callback_query(BeyonderOtherPathCall.filter())
async def other_path_start(callback: CallbackQuery, callback_data: BeyonderOtherPathCall, service: BeyonderService):
    await callback.answer()
    await service.other_path_start(callback_data.purpose_tg_id, callback_data.seq)


@beyonder_router.message(BeyonderState.other_path, F.text, ~F.text.startswith('/'))
async def other_path_input(message: Message, service: BeyonderService):
    if await service.fsm.is_prompt_reply(message):
        await service.other_path_input(message.text)

@beyonder_router.callback_query(PromotionPathsCall.filter())
async def promotion_paths(callback: CallbackQuery, callback_data: PromotionPathsCall, service: BeyonderService):
    await service.promotion_paths(callback_data.page, callback_data.search, callback_data.group)
    await callback.answer()

@beyonder_router.callback_query(PromotionBackCall.filter())
async def promotion_back(callback: CallbackQuery, service: BeyonderService):
    await service.promotion_back()
    await callback.answer()
