from aiogram import F, Router
from aiogram.enums import ChatType
from aiogram.filters import Command, CommandObject
from aiogram.types import CallbackQuery, Message
from telegram_click_aio.decorator import command

from app.command_metadata import COMMAND_METADATA
from app.service.buff_admin import BuffAdminService
from app.service.utils import DEFAULT_BOT_ERROR_HANDLER
from app.tg.callback.buff_admin import BuffAdminCall
from app.tg.fsm.state import BuffAdminState
from app.tg.middlewares import ServiceMiddleware

buff_admin_router = Router(name='buff_admin')
buff_admin_router.message.middleware(ServiceMiddleware(BuffAdminService))
buff_admin_router.callback_query.middleware(ServiceMiddleware(BuffAdminService))


@buff_admin_router.message(Command('buff'), F.text.regexp(r'^/buff(?:@\w+)?\s+\S'))
async def buff_admin_arguments(message: Message, command: CommandObject, service: BuffAdminService):
    await service.command(command.args or '')


@buff_admin_router.message(Command('buff'))
@command(name='buff', description=COMMAND_METADATA['buff']['description'], error_handler=DEFAULT_BOT_ERROR_HANDLER)
async def buff_admin(message: Message, service: BuffAdminService):
    await service.start()


@buff_admin_router.callback_query(BuffAdminCall.filter())
async def buff_action(callback: CallbackQuery, callback_data: BuffAdminCall, service: BuffAdminService):
    await service.action(callback_data)


@buff_admin_router.message(BuffAdminState.input, F.chat.type == ChatType.PRIVATE, F.text, ~F.text.startswith('/'))
async def buff_input(message: Message, service: BuffAdminService):
    await service.input()
