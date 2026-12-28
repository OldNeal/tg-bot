from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import CallbackQuery, Message
from telegram_click_aio.decorator import command

from app.command_metadata import COMMAND_METADATA
from app.service.buffs import BuffService
from app.service.utils import DEFAULT_BOT_ERROR_HANDLER
from app.tg.callback.base import MenuCall
from app.tg.callback.buffs import BuffCardCall, BuffPageCall, OrganBuffPageCall, OrganBuffCardCall
from app.tg.middlewares import ServiceMiddleware

buffs_router = Router()
buffs_router.message.middleware(ServiceMiddleware(BuffService))
buffs_router.callback_query.middleware(ServiceMiddleware(BuffService))


@buffs_router.message(Command('buffs'))
@command(name='buffs', description=COMMAND_METADATA['buffs']['description'], arguments=[], error_handler=DEFAULT_BOT_ERROR_HANDLER)
async def buffs_command(message: Message, service: BuffService):
    await service.page()


@buffs_router.callback_query(MenuCall.filter(F.where == 'buffs'))
async def buffs_menu(callback: CallbackQuery, callback_data: MenuCall, service: BuffService):
    await service.page()


@buffs_router.callback_query(BuffPageCall.filter())
async def buffs_page(callback: CallbackQuery, callback_data: BuffPageCall, service: BuffService):
    await service.page(history=callback_data.history, page=callback_data.page, part=callback_data.part, user_id=callback_data.user_id)


@buffs_router.callback_query(BuffCardCall.filter())
async def buffs_card(callback: CallbackQuery, callback_data: BuffCardCall, service: BuffService):
    await service.card(page=callback_data.page, token=callback_data.token, user_id=callback_data.user_id)


@buffs_router.callback_query(OrganBuffPageCall.filter())
async def organ_buffs_page(callback: CallbackQuery, callback_data: OrganBuffPageCall, service: BuffService):
    await service.organ_page(callback_data.context_ref, callback_data.page)


@buffs_router.callback_query(OrganBuffCardCall.filter())
async def organ_buffs_card(callback: CallbackQuery, callback_data: OrganBuffCardCall, service: BuffService):
    await service.organ_card(callback_data.context_ref, callback_data.page, callback_data.token)
