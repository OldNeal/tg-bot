from app.command_metadata import COMMAND_METADATA
from aiogram import F, Router
from aiogram.enums import ChatType
from aiogram.filters import Command, CommandObject, StateFilter
from aiogram.types import CallbackQuery, Message
from telegram_click_aio.decorator import command

from app.service.account_link import AccountLinkService
from app.service.utils import DEFAULT_BOT_ERROR_HANDLER
from app.tg.callback.account_link import LinkActionCall, MainDiscordLinkCall
from app.tg.fsm.state import AccountLinkState, MainState
from app.tg.middlewares import ServiceMiddleware


account_link_router = Router(name='account_link')
account_link_router.message.middleware(ServiceMiddleware(AccountLinkService))
account_link_router.callback_query.middleware(ServiceMiddleware(AccountLinkService))


@account_link_router.message(Command('link'))
@command(
    name='link',
    description=COMMAND_METADATA['link']['description'],
    arguments=[],
    error_handler=DEFAULT_BOT_ERROR_HANDLER,
)
async def link_discord_command(message: Message, command: CommandObject, service: AccountLinkService):
    await service.start_discord_link(command.args)


@account_link_router.callback_query(MainDiscordLinkCall.filter())
async def link_discord_call(callback: CallbackQuery, service: AccountLinkService):
    await service.start_discord_link()
    await callback.answer()


@account_link_router.callback_query(LinkActionCall.filter(), F.message.chat.type == ChatType.PRIVATE)
async def link_action(callback: CallbackQuery, callback_data: LinkActionCall, service: AccountLinkService):
    await service.link_action(callback_data.action, callback_data.request)
    await callback.answer()


@account_link_router.message(
    StateFilter(AccountLinkState.code, MainState.link_code),
    F.chat.type == ChatType.PRIVATE,
    F.text,
    ~F.text.startswith('/'),
    flags={'is_logging': False},
)
async def link_code_input(message: Message, service: AccountLinkService):
    await service.enter_link_code(message.text)


@account_link_router.message(
    StateFilter(AccountLinkState.discord_id, MainState.discord_link),
    F.chat.type == ChatType.PRIVATE,
    F.text,
    ~F.text.startswith('/'),
)
async def link_discord_input(message: Message, service: AccountLinkService):
    await service.create_discord_link(message.text)
