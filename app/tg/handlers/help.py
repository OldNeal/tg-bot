from app.command_metadata import COMMAND_METADATA
from telegram_click_aio.decorator import command
from aiogram.types import Message, CallbackQuery
from aiogram import Router, F, flags
from aiogram.exceptions import TelegramBadRequest
from aiogram.filters import Command

from app.service.help import HelpService
from app.service.utils import DEFAULT_BOT_ERROR_HANDLER
from app.tg.args import Optionals
from app.tg.callback.base import MenuCall
from app.tg.callback.help import BeyonderSistemCall, CmdListCall, SettingsHelpCall, HelpLLMCall, HelpLLMCancelCall, MadnessHelpCall
from app.tg.fsm.state import HelpState
from app.tg.middlewares import ServiceMiddleware

help_router = Router()
help_router.message.middleware(ServiceMiddleware(HelpService))
help_router.callback_query.middleware(ServiceMiddleware(HelpService))


@help_router.callback_query(HelpLLMCall.filter())
async def llm_start(callback: CallbackQuery, service: HelpService):
    await callback.answer()
    await service.llm_start()


@help_router.callback_query(HelpLLMCancelCall.filter())
async def llm_cancel(callback: CallbackQuery, service: HelpService):
    await callback.answer()
    await service.llm_cancel()


@help_router.message(HelpState.llm_question, F.text, ~F.text.startswith('/'))
async def llm_question(message: Message, service: HelpService):
    await service.llm_question(message.text)

@help_router.callback_query(MenuCall.filter(F.where == 'help'))
async def main_menu_call(callback: CallbackQuery, callback_data: MenuCall, service: HelpService):
    await service.main()

@help_router.callback_query(CmdListCall.filter())
async def main_menu_call(callback: CallbackQuery, callback_data: CmdListCall, service: HelpService):
    await service.cmds()

@help_router.callback_query(BeyonderSistemCall.filter())
async def beyonder_sistem_call(callback: CallbackQuery, callback_data: BeyonderSistemCall, service: HelpService):
    await service.beyonder_sistem()


@help_router.callback_query(SettingsHelpCall.filter())
async def settings_help_call(callback: CallbackQuery, callback_data: SettingsHelpCall, service: HelpService):
    try:
        await service.settings_help(callback_data.setting_type, callback_data.group)
    except TelegramBadRequest as error:
        if 'message is not modified' not in error.message:
            raise
    await callback.answer()


@help_router.message(Command('help'))
@command(
    name='help',
    description=COMMAND_METADATA['help']['description'],
    arguments=[
        Optionals.tg_id,
        Optionals.to_json,
        Optionals.is_reply,
        Optionals.is_admin,
    ],
    error_handler=DEFAULT_BOT_ERROR_HANDLER
)
async def cmd(
    message: Message,
    service: HelpService,
    purpose_tg_id: int | None = None,
    to_json: bool = False,
    is_reply: bool = False,
    is_admin: bool = False,
):
    await service.main()


@help_router.callback_query(MadnessHelpCall.filter())
async def madness_help_call(callback: CallbackQuery, service: HelpService):
    await service.madness_help()
    await callback.answer()
